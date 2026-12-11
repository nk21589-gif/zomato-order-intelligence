import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.compose import ColumnTransformer
from sklearn.metrics import average_precision_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from torch.utils.data import DataLoader, TensorDataset

from src.features import CAT_FEATURES, NUM_FEATURES, build_features, get_freq_counts
from src.mlp import CancelMLP

SEED = 42
torch.manual_seed(SEED)
np.random.seed(SEED)
COST_FN, COST_FP = 120, 15
MAX_EPOCHS, PATIENCE, BATCH = 60, 8, 256
WEIGHTS_PATH = "models/cancel_mlp.pt"

train_all = pd.read_csv("data/train_imputed.csv")
test = pd.read_csv("data/test_imputed.csv")

# stratified 20% validation split taken from the TRAINING set
sub, val = train_test_split(train_all, test_size=0.2, random_state=SEED,
                            stratify=train_all["cancelled"])
fc = get_freq_counts(sub)
prep = ColumnTransformer([
    ("num", StandardScaler(), NUM_FEATURES),
    ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT_FEATURES),
])
Xs = prep.fit_transform(build_features(sub, fc))          # preprocessing learned from sub only
Xv = prep.transform(build_features(val, fc))
Xt = prep.transform(build_features(test, fc))
ys, yv, yt = sub["cancelled"].to_numpy(), val["cancelled"].to_numpy(), test["cancelled"].to_numpy()
n_in = Xs.shape[1]
print("input width:", n_in, "| sub", len(sub), "| val", len(val), "| test", len(test))

Xs_t = torch.tensor(Xs, dtype=torch.float32)
ys_t = torch.tensor(ys, dtype=torch.float32)
Xv_t = torch.tensor(Xv, dtype=torch.float32)
yv_t = torch.tensor(yv, dtype=torch.float32)
pos_weight = torch.tensor([(ys == 0).sum() / (ys == 1).sum()], dtype=torch.float32)
criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)

model = CancelMLP(n_in)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode="max", factor=0.5, patience=3)
loader = DataLoader(TensorDataset(Xs_t, ys_t), batch_size=BATCH, shuffle=True,
                    generator=torch.Generator().manual_seed(SEED))

rows, best_pr, best_epoch, bad_epochs, best_val_logits = [], -1.0, 0, 0, None
start = time.time()
for epoch in range(1, MAX_EPOCHS + 1):
    model.train()
    total = 0.0
    for xb, yb in loader:
        optimizer.zero_grad()                       # 1 zero gradients
        logits = model(xb)                          # 2 forward pass
        loss = criterion(logits, yb)                # 3 loss
        loss.backward()                             # 4 backward pass
        optimizer.step()                            # 5 optimiser step
        total += loss.item() * len(xb)
    train_loss = total / len(Xs_t)
    lr_now = optimizer.param_groups[0]["lr"]

    model.eval()
    with torch.no_grad():                           # no gradient tracking for evaluation
        vlogits = model(Xv_t)
        val_loss = criterion(vlogits, yv_t).item()
        vprob = torch.sigmoid(vlogits).numpy()
    val_pr = average_precision_score(yv, vprob)
    scheduler.step(val_pr)
    rows.append({"epoch": epoch, "train_loss": round(train_loss, 4), "val_loss": round(val_loss, 4),
                 "val_pr_auc": round(val_pr, 4), "lr": lr_now})

    if val_pr > best_pr:
        best_pr, best_epoch, bad_epochs = val_pr, epoch, 0
        torch.save(model.state_dict(), WEIGHTS_PATH)
        best_val_logits = vlogits.numpy().copy()
    else:
        bad_epochs += 1
        if bad_epochs >= PATIENCE:
            break
print("stopped after epoch %d; best epoch %d with val PR-AUC %.4f; %.0f s"
      % (epoch, best_epoch, best_pr, time.time() - start))

# reload the best weights into a freshly constructed model and check the logits match
fresh = CancelMLP(n_in)
fresh.load_state_dict(torch.load(WEIGHTS_PATH, weights_only=True))
fresh.eval()
with torch.no_grad():
    reloaded = fresh(Xv_t).numpy()
diff = float(np.max(np.abs(reloaded - best_val_logits)))
print("max |logit difference| after reload: %.2e" % diff)
assert diff < 1e-6

# threshold chosen by cost on VALIDATION predictions (never on test)
vprob_best = 1 / (1 + np.exp(-best_val_logits))
def cost(y, flag):
    fn = np.sum((y == 1) & (flag == 0)); fp = np.sum((y == 0) & (flag == 1))
    return (COST_FN * fn + COST_FP * fp) / len(y) * 1000
thresholds = np.round(np.arange(0.05, 0.951, 0.01), 2)
costs = [cost(yv, (vprob_best >= t).astype(int)) for t in thresholds]
thr = float(thresholds[int(np.argmin(costs))])

with torch.no_grad():
    tprob = torch.sigmoid(fresh(torch.tensor(Xt, dtype=torch.float32))).numpy()
tflag = (tprob >= thr).astype(int)
print("chosen threshold (validation cost): %.2f" % thr)
print("test PR-AUC %.4f | recall %.3f | precision %.3f | cost INR %.1f per 1000" % (
    average_precision_score(yt, tprob), recall_score(yt, tflag), precision_score(yt, tflag, zero_division=0),
    cost(yt, tflag)))

table = pd.DataFrame(rows).to_markdown(index=False)
with open("reports/partB_neural_challenger.md", "w") as f:
    f.write("# Part B, Stage 3 - neural-network challenger (training log)\n\n")
    f.write("Stopped at epoch %d; best epoch %d (validation PR-AUC %.4f). Chosen threshold %.2f.\n\n"
            % (epoch, best_epoch, best_pr, thr))
    f.write(table + "\n")
print("wrote reports/partB_neural_challenger.md")