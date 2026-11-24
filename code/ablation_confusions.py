"""Which words get confused when a modality is removed at test time (supports the Fig. 7 interpretation).
Prints the confusions and draws fig8_ablation_confusions.png."""
import numpy as np, torch, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ms3_model import Gesture2Voice, idx, X, Y, CLASSES

m = Gesture2Voice(); m.load_state_dict(torch.load("ms3_model.pt")); m.eval()
te = idx[2]
# order words so gaze-sharing pairs sit next to each other
ORDER = ["yes", "thanks", "no", "pain", "water", "tired", "help", "more"]
perm = [CLASSES.index(w) for w in ORDER]
CONDS = [("all modalities", []), ("gaze only", [2, 3, 4, 5]), ("minus eyelid", [2]), ("minus brow", [3]), ("minus velocity", [4, 5])]

fig, axes = plt.subplots(1, 4, figsize=(15, 4.1))
k = 0
for name, z in CONDS:
    Xa = X.clone(); Xa[:, z, :] = 0
    with torch.no_grad(): p = m(Xa[te])[1].argmax(1)
    y = Y[te].tolist(); p = p.tolist()
    errs = {}
    for a, b in zip(y, p):
        if a != b: errs[f"{CLASSES[a]}->{CLASSES[b]}"] = errs.get(f"{CLASSES[a]}->{CLASSES[b]}", 0) + 1
    print(f"{name:15s} | errors {sum(errs.values()):3d} | " + ", ".join(f"{e} x{v}" for e, v in sorted(errs.items(), key=lambda t: -t[1])))
    if name == "minus velocity": continue
    cm = np.zeros((8, 8), int)
    for a, b in zip(y, p): cm[perm.index(a), perm.index(b)] += 1
    ax = axes[k]; k += 1
    ax.imshow(cm, cmap="Blues", vmin=0, vmax=15)
    for i in range(8):
        for j in range(8):
            if cm[i, j]: ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=8, color="white" if cm[i, j] > 8 else "black")
    for s in range(0, 8, 2):   # outline the gaze-sharing pairs
        ax.add_patch(plt.Rectangle((s - .5, s - .5), 2, 2, fill=False, ec="#db2777", lw=1.6))
    ax.set_xticks(range(8)); ax.set_xticklabels(ORDER, rotation=60, fontsize=8)
    ax.set_yticks(range(8)); ax.set_yticklabels(ORDER if k == 1 else [""] * 8, fontsize=8)
    acc = np.trace(cm) / cm.sum()
    ax.set_title(f"{name}  (acc {acc:.2f})", fontsize=10)
    ax.set_xlabel("predicted word", fontsize=8)
axes[0].set_ylabel("true word", fontsize=8)
plt.suptitle("Fig. 8 - Test-set confusion matrices when modalities are removed at inference "
             "(pink boxes = word pairs that share the same gaze path)", fontsize=10)
plt.tight_layout(); plt.savefig("fig8_ablation_confusions.png", dpi=130)
