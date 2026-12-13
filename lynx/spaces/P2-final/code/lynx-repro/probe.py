"""MLP probe training (torch imported lazily). Spec: paper Sec. 3.3 + App. B, PLAN s3.2 pins.

Architecture: Linear(d,256) - GELU - Linear(256,64) - GELU - Linear(64,1); the output is a LOGIT
(the sigmoid is only used inside the loss), and the exit rule works on logits.
Loss: class-weighted BCE of paper Eq. 9 (mean over the batch of w_y * bce), weights from the 80%
training part. Optimiser Adam lr 1e-3 wd 1e-4, batch 64, <= 50 epochs, early stopping with
patience 5 on the validation weighted loss, best weights restored (stopping metric: ours).
Input features are z-scored with the training-part mean/std (ours, paper is silent).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import protocol as P
from probe_data import class_weights, grouped_stratified_split


@dataclass
class TrainedProbe:
    state: dict
    mean: np.ndarray
    std: np.ndarray
    activation: str
    history: list[dict]
    in_dim: int

    def logits(self, feats: np.ndarray, device: str = "cpu", batch: int = 8192) -> np.ndarray:
        import torch

        net = _build(self.in_dim, self.activation).to(device)
        net.load_state_dict({k: v.to(device) for k, v in self.state.items()})
        net.eval()
        x = ((np.asarray(feats, dtype=np.float32) - self.mean) / self.std).astype(np.float32)
        out = []
        with torch.no_grad():
            for i in range(0, len(x), batch):
                out.append(net(torch.from_numpy(x[i : i + batch]).to(device)).squeeze(-1).float().cpu().numpy())
        return np.concatenate(out) if out else np.zeros(0, dtype=np.float32)


def _build(in_dim: int, activation: str):
    import torch.nn as nn

    act = {"gelu": nn.GELU, "relu": nn.ReLU}[activation]
    h1, h2 = P.PROBE_HIDDEN
    return nn.Sequential(nn.Linear(in_dim, h1), act(), nn.Linear(h1, h2), act(), nn.Linear(h2, 1))


def train_probe(
    feats: np.ndarray,
    labels: np.ndarray,
    groups: np.ndarray,
    seed: int,
    *,
    activation: str = "gelu",
    device: str = "cpu",
    max_epochs: int = P.PROBE_MAX_EPOCHS,
) -> TrainedProbe:
    import torch

    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    tr_mask, va_mask = grouped_stratified_split(groups, labels, P.PROBE_VAL_FRAC, seed)
    x = np.asarray(feats, dtype=np.float32)
    y = np.asarray(labels).astype(np.float32)
    mean = x[tr_mask].mean(axis=0)
    std = x[tr_mask].std(axis=0) + 1e-6
    xs = ((x - mean) / std).astype(np.float32)
    w0, w1 = class_weights(y[tr_mask])

    net = _build(x.shape[1], activation).to(device)
    opt = torch.optim.Adam(net.parameters(), lr=P.PROBE_LR, weight_decay=P.PROBE_WEIGHT_DECAY)
    bce = torch.nn.BCEWithLogitsLoss(reduction="none")
    wt = torch.tensor([w0, w1], dtype=torch.float32, device=device)

    def loss_of(xb, yb):
        per = bce(net(xb).squeeze(-1), yb)
        return (per * wt[yb.long()]).mean()  # paper Eq. 9: weighted terms averaged over the batch

    xt = torch.from_numpy(xs[tr_mask]).to(device)
    yt = torch.from_numpy(y[tr_mask]).to(device)
    xv = torch.from_numpy(xs[va_mask]).to(device)
    yv = torch.from_numpy(y[va_mask]).to(device)

    best, best_state, bad, history = float("inf"), None, 0, []
    n = len(xt)
    for epoch in range(max_epochs):
        net.train()
        perm = torch.from_numpy(rng.permutation(n)).to(device)
        tot = 0.0
        for i in range(0, n, P.PROBE_BATCH):
            idx = perm[i : i + P.PROBE_BATCH]
            opt.zero_grad()
            loss = loss_of(xt[idx], yt[idx])
            loss.backward()
            opt.step()
            tot += float(loss.detach()) * len(idx)
        net.eval()
        with torch.no_grad():
            val = float(loss_of(xv, yv)) if len(xv) else tot / n
        history.append({"epoch": epoch, "train_loss": tot / n, "val_loss": val})
        if val < best - 1e-9:
            best, bad = val, 0
            best_state = {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}
        else:
            bad += 1
            if bad >= P.PROBE_PATIENCE:
                break
    assert best_state is not None
    return TrainedProbe(best_state, mean, std, activation, history, x.shape[1])
