"""Models. M0 = gbdt on feature blocks. M7 = latent affinity + explicit circuit link.

M7 is the differentiator (docs/13 section 5.1): instead of regressing brightness directly,
learn a latent binding score and pass it through the circuit's saturating, inverted transfer
function, with the floor/ceiling fitted (optionally per protein). Censoring is then handled by
the model's shape rather than by deleting rows.
"""
from __future__ import annotations

from typing import Any

import numpy as np


# ----------------------------------------------------------------- M0 / baselines

def _fit_gbdt(X, y, cfg, Xv=None, yv=None, on_epoch=None):
    m = cfg["model"]
    try:
        from catboost import CatBoostRegressor

        mod = CatBoostRegressor(
            iterations=m["iterations"], depth=m["depth"], learning_rate=m["lr"],
            loss_function="RMSE", random_seed=cfg["seed"], verbose=0,
        )
        mod.fit(X, y)
        return mod, "catboost"
    except ImportError:
        from sklearn.ensemble import HistGradientBoostingRegressor

        mod = HistGradientBoostingRegressor(
            max_iter=m["iterations"], max_depth=m["depth"],
            learning_rate=m["lr"], random_state=cfg["seed"],
        )
        mod.fit(X, y)
        return mod, "sklearn-hgb"


def _fit_ridge(X, y, cfg, Xv=None, yv=None, on_epoch=None):
    from sklearn.linear_model import RidgeCV

    mod = RidgeCV(alphas=np.logspace(-2, 4, 13))
    mod.fit(X, y)
    return mod, "ridge"


class _Mean:
    def __init__(self, v: float) -> None:
        self.v = v

    def predict(self, X):
        return np.full(len(X), self.v)


def _fit_mean(X, y, cfg, Xv=None, yv=None, on_epoch=None):
    return _Mean(float(np.mean(y))), "mean"


# ----------------------------------------------------------------- M7 latent affinity

class LatentAffinity:
    """brightness = B_max - (B_max - B_min) * sigmoid(k * (score(x) - theta)).

    score() is an MLP on the concatenated feature vector; B_min/B_max/k/theta are learned.
    Exposes .affinity(X) -- an interpretable latent scale, which is what you plot and what the
    design panel ranks on. Never call it Kd.
    """

    def __init__(self, cfg: dict[str, Any]) -> None:
        self.cfg = cfg
        self.m = cfg["model"]

    def fit(self, X, y, Xv=None, yv=None, on_epoch=None):
        import torch
        import torch.nn as nn

        torch.manual_seed(self.cfg["seed"])
        dev = "cuda" if torch.cuda.is_available() and self.m.get("device", "auto") != "cpu" else "cpu"
        self.dev = dev
        h = int(self.m.get("hidden", 256))
        epochs = int(self.m.get("epochs", 200))
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-6
        Xt = torch.tensor((X - self.mu) / self.sd, dtype=torch.float32, device=dev)
        yt = torch.tensor(y, dtype=torch.float32, device=dev)
        lo, hi = float(np.quantile(y, 0.02)), float(np.quantile(y, 0.98))

        self.net = nn.Sequential(
            nn.Linear(X.shape[1], h), nn.GELU(), nn.Dropout(float(self.m.get("dropout", 0.1))),
            nn.Linear(h, h // 2), nn.GELU(), nn.Linear(h // 2, 1),
        ).to(dev)
        self.b_min = nn.Parameter(torch.tensor(lo, device=dev))
        self.b_max = nn.Parameter(torch.tensor(hi, device=dev))
        self.log_k = nn.Parameter(torch.tensor(0.0, device=dev))
        self.theta = nn.Parameter(torch.tensor(0.0, device=dev))
        params = list(self.net.parameters()) + [self.b_min, self.b_max, self.log_k, self.theta]
        opt = torch.optim.AdamW(params, lr=float(self.m.get("lr_nn", 3e-3)), weight_decay=1e-4)
        bs = int(self.m.get("batch_size", 512))
        n = len(Xt)
        for ep in range(epochs):
            perm = torch.randperm(n, device=dev)
            running, nb = 0.0, 0
            for s in range(0, n, bs):
                idx = perm[s : s + bs]
                opt.zero_grad()
                pred = self._forward(Xt[idx])
                loss = ((pred - yt[idx]) ** 2).mean()
                loss.backward()
                opt.step()
                running += float(loss.detach())
                nb += 1
            if on_epoch is not None and (ep % max(1, epochs // 50) == 0 or ep == epochs - 1):
                # the fitted circuit parameters are themselves the interesting curve to watch:
                # if b_min/b_max collapse together the model has stopped using the sigmoid at all
                on_epoch(
                    ep,
                    train_mse=running / max(1, nb),
                    circuit_b_min=float(self.b_min),
                    circuit_b_max=float(self.b_max),
                    circuit_k=float(self.log_k.exp()),
                    circuit_theta=float(self.theta),
                )
        self.params_ = {
            "b_min": float(self.b_min), "b_max": float(self.b_max),
            "k": float(self.log_k.exp()), "theta": float(self.theta),
        }
        return self

    def _forward(self, Xt):
        import torch

        score = self.net(Xt).squeeze(-1)
        k = self.log_k.exp()
        return self.b_max - (self.b_max - self.b_min) * torch.sigmoid(k * (score - self.theta))

    def _prep(self, X):
        import torch

        return torch.tensor((X - self.mu) / self.sd, dtype=torch.float32, device=self.dev)

    def predict(self, X):
        import torch

        with torch.no_grad():
            return self._forward(self._prep(X)).cpu().numpy()

    def affinity(self, X):
        import torch

        with torch.no_grad():
            return self.net(self._prep(X)).squeeze(-1).cpu().numpy()


def _fit_latent(X, y, cfg, Xv=None, yv=None, on_epoch=None):
    return LatentAffinity(cfg).fit(X, y, Xv, yv, on_epoch=on_epoch), "latent_affinity"


FITTERS = {
    "gbdt": _fit_gbdt,
    "ridge": _fit_ridge,
    "mean": _fit_mean,
    "latent_affinity": _fit_latent,
}


def fit(X, y, cfg, Xv=None, yv=None, on_epoch=None):
    name = cfg["model"]["name"]
    if name not in FITTERS:
        raise ValueError(f"unknown model {name!r}; have {sorted(FITTERS)}")
    if cfg["loss"]["name"] not in ("l2",) and name in ("gbdt", "ridge", "mean"):
        raise NotImplementedError(
            f"loss {cfg['loss']['name']!r} is not implemented for {name!r}. "
            "Use data.y_transform='rank' for a rank objective, or model 'latent_affinity'."
        )
    return FITTERS[name](X, y, cfg, Xv, yv, on_epoch=on_epoch)
