"""Redraw fig4 (training curves) and fig5 (target vs generated mel) from the saved model and
training history, without retraining. Same plotting code as ms3_model.py."""
import numpy as np, torch, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ms3_model import Gesture2Voice, idx, X, M, Y, CLASSES, dev

Hh = np.load("ms3_history.npz"); h = Hh["hist"]; b_glob, b_cls = float(Hh["b_glob"]), float(Hh["b_cls"])
ep = np.arange(1, len(h) + 1)
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
ax[0].plot(ep, h[:, 0], label="train L1"); ax[0].plot(ep, h[:, 1], label="val L1")
ax[0].axhline(b_cls, ls="--", c="gray", label="oracle class-mean baseline")
ax[0].axhline(b_glob, ls=":", c="gray", label="global-mean baseline")
ax[0].set_xlabel("epoch"); ax[0].set_ylabel("L1 (z-scored log-mel)"); ax[0].legend(fontsize=7)
ax[1].plot(ep, h[:, 2], c="g"); ax[1].set_xlabel("epoch"); ax[1].set_ylabel("val word accuracy (aux head)")
plt.suptitle("Fig. 4 - Training: L1 loss vs. baselines, and validation word accuracy", fontsize=10)
plt.tight_layout(); plt.savefig("fig4_training.png", dpi=130); plt.close()

model = Gesture2Voice().to(dev); model.load_state_dict(torch.load("ms3_model.pt", map_location=dev)); model.eval()
j = idx[2][int(np.where(Y[idx[2]].numpy() == CLASSES.index("thanks"))[0][0])]
with torch.no_grad(): pm = model(X[j:j + 1].to(dev))[0][0].cpu().numpy()
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
for a, img, ttl in ((ax[0], M[j].numpy(), 'target "thanks"'), (ax[1], pm, "generated from movement")):
    a.imshow(img, origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, 80], vmin=M[j].min(), vmax=M[j].max())
    a.set_title(ttl); a.set_xlabel("time (s)"); a.set_ylabel("mel bin")
plt.suptitle('Fig. 5 - Held-out test word "thanks": target mel vs. mel generated from movement', fontsize=10)
plt.tight_layout(); plt.savefig("fig5_pred_vs_target.png", dpi=130); plt.close()
print("fig4, fig5 written")
