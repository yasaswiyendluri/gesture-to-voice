import numpy as np, torch, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ms3_model import Gesture2Voice, idx, X, M, Y, CLASSES, dev, SPEECH

model = Gesture2Voice().to(dev)
model.load_state_dict(torch.load("ms3_model.pt", map_location=dev))
model.eval()

torch.manual_seed(0)
te = idx[2]

# oracle class-mean baseline measured on SPEECH FRAMES (same metric as the curves below;
# the 0.159 printed by ms3 is over all frames and is not comparable to l1s)
_trn = idx[0]
_cm = torch.stack([M[_trn][Y[_trn] == c].mean(0) for c in range(8)])
_err = (M[te] - _cm[Y[te]]).abs()
_sm = SPEECH[te][:, None, :].expand_as(_err)
ORACLE_L1S = _err[_sm].mean().item()
print(f"oracle class-mean baseline | L1 all {(_err.mean().item()):.3f} | L1 speech {ORACLE_L1S:.3f}")

def batched_eval(X_in, ids):
    tot = {"l1": 0., "l1s": 0., "acc": 0., "n": 0}
    for i in range(0, len(ids), 32):
        b = ids[i:i+32]
        x, m, y = X_in[b].to(dev), M[b].to(dev), Y[b].to(dev)
        with torch.no_grad():
            pm, lg = model(x)
        l1 = (pm - m).abs()
        sm = SPEECH[b].to(dev)[:, None, :].expand_as(l1)
        n = len(b)
        tot["n"] += n
        tot["l1"] += l1.mean().item() * n
        tot["l1s"] += l1[sm].mean().item() * n
        tot["acc"] += (lg.argmax(1) == y).float().sum().item()
    return {k: v / tot["n"] for k, v in tot.items() if k != "n"}

# ---------- 1) noise robustness: inject gaussian noise into z-scored gesture signals ----------
noise_levels = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]   # std, in z-score units
g = torch.Generator().manual_seed(0)
rob_l1, rob_acc = [], []
for s in noise_levels:
    Xn = X.clone()
    Xn[te] = X[te] + torch.randn(X[te].shape, generator=g) * s
    r = batched_eval(Xn, te)
    rob_l1.append(r["l1s"]); rob_acc.append(r["acc"])
    print(f"noise std {s:4.2f} | L1 speech {r['l1s']:.3f} | word acc {r['acc']:.2f}")

# ---------- 2) modality ablation: zero channels at inference (z-score 0 = channel's train mean) ----------
# channel order from Milestone 2: 0 gaze_x, 1 gaze_y, 2 eyelid, 3 brow, 4 vel_x, 5 vel_y
ABLATIONS = {
    "gaze only":           [2, 3, 4, 5],
    "gaze+blink+brow":     [4, 5],
    "full (6ch, trained)": [],
    "full minus eyelid":   [2],
    "full minus brow":     [3],
}   # ("full minus velocity" would be identical to "gaze+blink+brow")
abl_results = {}
for name, zero_ch in ABLATIONS.items():
    Xa = X.clone()
    if zero_ch:
        Xa[:, zero_ch, :] = 0.0
    r = batched_eval(Xa, te)
    abl_results[name] = r
    print(f"{name:22s} | L1 all {r['l1']:.3f} | L1 speech {r['l1s']:.3f} | word acc {r['acc']:.2f}")

# ---------- self-check: zero-noise and no-masking must agree exactly (same inputs, same model) ----------
assert abs(rob_l1[0] - abl_results["full (6ch, trained)"]["l1s"]) < 1e-6, "baseline mismatch"
print("consistency check passed: noise=0 matches full-modality baseline")

# ---------- figure ----------
# four single-axis panels (no twin axes): noise -> accuracy, noise -> L1, ablation -> accuracy, ablation -> L1
fig, ax = plt.subplots(1, 4, figsize=(16, 4))
ax[0].plot(noise_levels, rob_acc, "o-", color="C0")
ax[0].axhline(0.125, ls="--", c="gray"); ax[0].text(3, 0.15, "chance", ha="right", fontsize=8, color="gray")
ax[0].set_ylim(0, 1.05); ax[0].set_xlabel("injected noise (z-score std)"); ax[0].set_ylabel("word accuracy")
ax[0].set_title("(a) Noise: word accuracy")
ax[1].plot(noise_levels, rob_l1, "o-", color="C1")
ax[1].axhline(ORACLE_L1S, ls="--", c="gray"); ax[1].text(0, ORACLE_L1S + 0.01, f"oracle class-mean ({ORACLE_L1S:.3f})", fontsize=8, color="gray")
ax[1].set_xlabel("injected noise (z-score std)"); ax[1].set_ylabel("L1, speech frames")
ax[1].set_title("(b) Noise: speech error")

names = list(abl_results.keys())
l1s = [abl_results[n]["l1s"] for n in names]; accs = [abl_results[n]["acc"] for n in names]
ypos = np.arange(len(names))[::-1]
for a, v, col, lab, ttl in ((ax[2], accs, "C0", "word accuracy", "(c) Ablation: word accuracy"),
                            (ax[3], l1s, "C1", "L1, speech frames", "(d) Ablation: speech error")):
    a.barh(ypos, v, color=col, height=0.6)
    for y, val in zip(ypos, v): a.text(val, y, f" {val:.2f}", va="center", fontsize=8)
    a.set_yticks(ypos); a.set_yticklabels(names if a is ax[2] else [""] * len(names), fontsize=8)
    a.set_xlabel(lab); a.set_title(ttl); a.set_xlim(0, max(v) * 1.2)
plt.suptitle("Fig. 7 - Robustness of the trained model on the 120-sample test set (no retraining)", fontsize=10)
plt.tight_layout()
plt.savefig("fig7_robustness_ablation.png", dpi=130)

# ---------- summary table ----------
print("\n| Condition             | L1 speech | Word acc |")
print("|------------------------|-----------|----------|")
for n in names:
    print(f"| {n:22s} | {abl_results[n]['l1s']:.3f}     | {abl_results[n]['acc']:.2f}     |")
