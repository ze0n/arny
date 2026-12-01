# H12 — for an engineer

`model.name=latent_affinity`. Learned `b_min, b_max, log_k, theta` plus an MLP
(Linear->GELU->Dropout->Linear->GELU->Linear). The fitted circuit parameters stream to MLflow
every epoch — if `b_min` and `b_max` collapse together, the model has stopped using the
sigmoid and is doing plain regression.

**Known limitation, and it is the whole story:** this is an MLP over ~361 *concatenated*
features. There is no bilinear or cross-attention interaction head, so structurally it can
do nothing a GBDT cannot, while paying for the sigmoid constraint. See H17, which is the
real test of the idea.
