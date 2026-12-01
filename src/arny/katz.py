"""Katz et al. 2021 as the published baseline, reproduced from the paper's Methods.

Two models, both fitted PER PROTEIN -- the paper never built a cross-protein model, which is
why the unseen-protein question starts where this file ends.

  WT-specific    one-hot 4xL of sites whose length equals that protein's WT site, MLP.
                 Paper: Pearson 0.27-0.59 on a held-out 20%.
  whole-library  one-hot 4x50 sequence padded with the real transcriptomic flanks, stacked on
                 5x50 of structural context (LS/B/US/L/N), one conv layer + one hidden layer.
                 Paper: Pearson > 0.44 for each protein, AUC > 0.59.

Hyper-parameters are the paper's FINAL published values for the delta = C context (Tables 1 and
2), which is the only context in this dataset. The 25-set random search is therefore not on the
critical path; it reruns as a check, not as the primary result.

Deviations from the paper, all forced by the distributed file, all of them reducing our numbers:
  - one spacer context (C) instead of two, so ~8.5k rows per protein against the paper's ~17k;
  - `structure` is read from the file rather than recomputed with RNAfold;
  - the paper reports Pearson; we report Pearson to compare and Spearman as well, because the
    label is unbounded below (to -249) and one outlier moves Pearson far more than Spearman.
"""
from __future__ import annotations

import numpy as np

from . import anatomy

# Methods, "Whole-library binding model", verbatim.
PAPER_UPSTREAM = ("AATTGTGAGCGCTCACAATTATGATAGATTCAATTGGATTAATTAAA"
                  "GAGGAGAAAGGTACCCATG")
PAPER_DOWNSTREAM = ("GTGAGCAAGGGCGAGGAGGATAACATGGCCATCATCAAGGAGTTCATG"
                    "CGCTTCAAGGTGCACATGGAGGGCTCCGTGAACGGCCACGAGTTCGAG"
                    "ATCGAGGGCGAGGGCGAGGGCCGCCCCTACGAGGGCACCCAGACCGCC"
                    "AAGCTGAAGGTGACCAAGGGTGGCCCCCTGCCCTTCGCCTGGGACATC"
                    "CTGTCCCCTCAGTTCATGTACGGCTCCAAGGCCTACGTGAAGCACC")

WL_LENGTH = 50
WL_UPSTREAM_NT = 10          # "overall 10 nt were added upstream": 9 nt flank + the C prefix
ALPHABET = "ACGU"
_AIDX = {c: i for i, c in enumerate(ALPHABET)}

#: WT binding-site length per protein, from RBPs.csv. The WT-specific subset is sites of this length.
WT_LENGTH = {"PP7": 25, "MS2": 19, "Qb": 20}

#: Table 1, delta = C columns: (hidden layer sizes, activation, epochs).
KATZ_WT_HP = {
    "MS2": {"nodes": [15], "activation": "tanh", "epochs": 100},
    "Qb": {"nodes": [20], "activation": "relu", "epochs": 90},
    "PP7": {"nodes": [30, 30], "activation": "relu", "epochs": 30},
}
WT_COMMON = {"lr": 1e-3, "batch_size": 8, "dropout": 0.2}

#: Table 2, identical for all three proteins.
KATZ_WL_HP = {"nodes": [45], "kernel_length": 5, "kernel_number": 24, "epochs": 30}
WL_COMMON = {"lr": 1e-3, "batch_size": 16}

BINDER_THRESHOLD = 3.5       # Eq. 21: positive-control mean minus one standard deviation


def _rna(s: str) -> str:
    return s.strip().upper().replace("T", "U")


def onehot_seq(seq: str) -> np.ndarray:
    """(4, L) one-hot. A character outside ACGU gives an all-zero column."""
    M = np.zeros((4, len(seq)), dtype=np.float32)
    for k, ch in enumerate(seq):
        i = _AIDX.get(ch)
        if i is not None:
            M[i, k] = 1.0
    return M


def encode_wt_specific(seqs: list[str]) -> np.ndarray:
    """(N, 4*L) flattened one-hot. Every sequence must share one length."""
    seqs = [_rna(s) for s in seqs]
    lens = {len(s) for s in seqs}
    if len(lens) != 1:
        raise ValueError(f"WT-specific model needs one length, got {sorted(lens)}")
    return np.stack([onehot_seq(s).ravel() for s in seqs])


def encode_whole_library(seqs: list[str], structures: list[str], prefix: str = "C") -> np.ndarray:
    """(N, 9, 50): four sequence rows over the padded transcript, five structure rows over the site.

    The paper zeroes the structure matrix outside the binding site, so the flanks carry sequence
    only -- which is also why constant flanks cannot leak: a convolution sees them identically in
    every row.
    """
    up = _rna(PAPER_UPSTREAM)[-(WL_UPSTREAM_NT - len(prefix)):] + _rna(prefix)
    down = _rna(PAPER_DOWNSTREAM)
    if len(up) != WL_UPSTREAM_NT:
        raise ValueError(f"upstream pad is {len(up)} nt, expected {WL_UPSTREAM_NT}")
    out = np.zeros((len(seqs), 9, WL_LENGTH), dtype=np.float32)
    for r, (s, ss) in enumerate(zip(seqs, structures)):
        s = _rna(s)
        if len(s) != len(ss):
            raise ValueError(f"sequence {len(s)} nt vs structure {len(ss)} nt at row {r}")
        tail = WL_LENGTH - WL_UPSTREAM_NT - len(s)
        if tail < 0:
            raise ValueError(f"a site of {len(s)} nt does not fit {WL_LENGTH} nt with padding")
        full = up + s + down[:tail]
        out[r, :4, :] = onehot_seq(full)
        out[r, 4:, WL_UPSTREAM_NT:WL_UPSTREAM_NT + len(s)] = anatomy.onehot(ss)
    return out


# --------------------------------------------------------------------------- models

def _act(name: str):
    import torch.nn as nn
    return {"relu": nn.ReLU, "tanh": nn.Tanh, "identity": nn.Identity}[name]()


class KatzMLP:
    """WT-specific model: 1-2 hidden layers, dropout 0.2, identity output, MSE, ADAM."""

    def __init__(self, hp: dict, seed: int = 0) -> None:
        self.hp, self.seed = hp, seed

    def fit(self, X: np.ndarray, y: np.ndarray, on_epoch=None):
        import torch
        import torch.nn as nn
        torch.manual_seed(self.seed)
        drop = self.hp.get("dropout", WT_COMMON["dropout"])
        layers: list = []
        d = X.shape[1]
        for h in list(self.hp["nodes"]):
            layers += [nn.Linear(d, h), _act(self.hp["activation"]), nn.Dropout(drop)]
            d = h
        layers += [nn.Linear(d, 1)]
        self.net = nn.Sequential(*layers)
        self._train(X, y, self.hp["epochs"], self.hp.get("batch_size", WT_COMMON["batch_size"]),
                    self.hp.get("lr", WT_COMMON["lr"]), on_epoch)
        return self

    def _train(self, X, y, epochs, bs, lr, on_epoch):
        import torch
        Xt = torch.tensor(X, dtype=torch.float32)
        yt = torch.tensor(y, dtype=torch.float32)
        opt = torch.optim.Adam(self.net.parameters(), lr=lr)
        n = len(Xt)
        for ep in range(int(epochs)):
            self.net.train()
            perm = torch.randperm(n)
            run, nb = 0.0, 0
            for s in range(0, n, int(bs)):
                idx = perm[s:s + int(bs)]
                opt.zero_grad()
                loss = ((self.net(Xt[idx]).squeeze(-1) - yt[idx]) ** 2).mean()
                loss.backward()
                opt.step()
                run += float(loss.detach())
                nb += 1
            if on_epoch:
                on_epoch(ep, train_mse=run / max(1, nb))

    def predict(self, X: np.ndarray) -> np.ndarray:
        import torch
        self.net.eval()
        with torch.no_grad():
            return self.net(torch.tensor(X, dtype=torch.float32)).squeeze(-1).numpy()


class KatzCrossCNN(KatzMLP):
    """Beyond the paper: one model over all three proteins, protein identity entering as its site.

    The published models are per protein, so they have nothing to say about a protein they were
    not fitted on. The minimal honest extension keeps the paper's encoder and gives the protein
    a side of its own: its wild-type binding site, encoded by the identical 9 x 50 scheme and
    passed through the SAME convolution. Weight sharing is the point -- the conv then reads
    hairpin anatomy wherever it appears, so a protein held out entirely is still described by
    something the model has learned to read, rather than by an index it has never seen.

    `fit` takes X as a pair (aptamer_tensor, protein_tensor), both (N, 9, 50).
    """

    def _build(self, shapes):
        import torch.nn as nn
        ks, nf = int(self.hp["kernel_length"]), int(self.hp["kernel_number"])
        nodes = list(self.hp["nodes"])
        c_in, L = shapes
        conv_out = nf * (L - ks + 1)

        class Net(nn.Module):
            def __init__(self) -> None:
                super().__init__()
                self.conv = nn.Conv1d(c_in, nf, ks)       # shared by both sides
                self.relu = nn.ReLU()
                mlp: list = []
                d = conv_out * 2
                for h in nodes:
                    mlp += [nn.Linear(d, h), nn.ReLU()]
                    d = h
                mlp += [nn.Linear(d, 1)]
                self.head = nn.Sequential(*mlp)

            def forward(self, xa, xp):
                a = self.relu(self.conv(xa)).flatten(1)
                p = self.relu(self.conv(xp)).flatten(1)
                import torch
                return self.head(torch.cat([a, p], dim=1))

        return Net()

    def fit(self, X, y: np.ndarray, on_epoch=None):
        import torch
        torch.manual_seed(self.seed)
        Xa, Xp = X
        self.net = self._build((Xa.shape[1], Xa.shape[2]))
        at = torch.tensor(Xa, dtype=torch.float32)
        pt = torch.tensor(Xp, dtype=torch.float32)
        yt = torch.tensor(y, dtype=torch.float32)
        bs = int(self.hp.get("batch_size", WL_COMMON["batch_size"]))
        opt = torch.optim.Adam(self.net.parameters(),
                               lr=float(self.hp.get("lr", WL_COMMON["lr"])))
        n = len(at)
        for ep in range(int(self.hp["epochs"])):
            self.net.train()
            perm = torch.randperm(n)
            run, nb = 0.0, 0
            for s in range(0, n, bs):
                idx = perm[s:s + bs]
                opt.zero_grad()
                loss = ((self.net(at[idx], pt[idx]).squeeze(-1) - yt[idx]) ** 2).mean()
                loss.backward()
                opt.step()
                run += float(loss.detach())
                nb += 1
            if on_epoch:
                on_epoch(ep, train_mse=run / max(1, nb))
        return self

    def predict(self, X) -> np.ndarray:
        import torch
        Xa, Xp = X
        self.net.eval()
        with torch.no_grad():
            return self.net(torch.tensor(Xa, dtype=torch.float32),
                            torch.tensor(Xp, dtype=torch.float32)).squeeze(-1).numpy()


def encode_proteins(names: list[str], rbp_table) -> np.ndarray:
    """(N, 9, 50) for the protein side: each protein's wild-type site, same encoder as the aptamer.

    `rbp_table` is RBPs.csv as a DataFrame, keyed on `name`.
    """
    wt = rbp_table.set_index("name")[["wt_binding_site_rna", "wt_binding_site_structure"]]
    uniq = sorted(set(names))
    missing = [p for p in uniq if p not in wt.index]
    if missing:
        raise ValueError(f"no wild-type site in RBPs.csv for {missing}")
    enc = {p: encode_whole_library([wt.loc[p, "wt_binding_site_rna"]],
                                   [wt.loc[p, "wt_binding_site_structure"]])[0] for p in uniq}
    return np.stack([enc[p] for p in names])


class KatzCNN(KatzMLP):
    """Whole-library model: one conv layer over the 9 x 50 matrix, one hidden layer, identity out."""

    def fit(self, X: np.ndarray, y: np.ndarray, on_epoch=None):
        import torch
        import torch.nn as nn
        torch.manual_seed(self.seed)
        ks, nf = int(self.hp["kernel_length"]), int(self.hp["kernel_number"])
        nodes = list(self.hp["nodes"])
        c_in, L = X.shape[1], X.shape[2]
        conv_out = nf * (L - ks + 1)

        class Net(nn.Module):
            def __init__(self) -> None:
                super().__init__()
                self.conv = nn.Conv1d(c_in, nf, ks)
                self.relu = nn.ReLU()
                mlp: list = []
                d = conv_out
                for h in nodes:
                    mlp += [nn.Linear(d, h), nn.ReLU()]
                    d = h
                mlp += [nn.Linear(d, 1)]
                self.head = nn.Sequential(*mlp)

            def forward(self, x):
                return self.head(self.relu(self.conv(x)).flatten(1))

        self.net = Net()
        self._train(X, y, self.hp["epochs"], self.hp.get("batch_size", WL_COMMON["batch_size"]),
                    self.hp.get("lr", WL_COMMON["lr"]), on_epoch)
        return self


# --------------------------------------------------------------------------- metrics

def auc(y_binary: np.ndarray, score: np.ndarray) -> float:
    """Mann-Whitney AUC with ties averaged. No sklearn dependency."""
    pos, neg = score[y_binary == 1], score[y_binary == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    allv = np.concatenate([pos, neg])
    order = np.argsort(allv, kind="mergesort")
    sv = allv[order]
    ranks = np.empty(len(allv), dtype=np.float64)
    i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        ranks[i:j + 1] = (i + j) / 2.0 + 1.0
        i = j + 1
    r = np.empty(len(allv), dtype=np.float64)
    r[order] = ranks
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))
