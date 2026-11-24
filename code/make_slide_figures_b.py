"""Slide-sized RESULT figures (need the trained model + results.json).
One idea per chart, single y-axis, direct labels, exact slot sizes (true point sizes)."""
import os, json, numpy as np, torch
from slide_style import *
from ms3_model import Gesture2Voice, idx, X, M, Y, CLASSES

setup_mpl()
O = lambda n: os.path.join("slide_figs", n)
R = json.load(open("results.json"))
H = np.load("ms3_history.npz")
model = Gesture2Voice(); model.load_state_dict(torch.load("ms3_model.pt")); model.eval()


def hbars(ax, labels, vals, colors, fmt="{:.3f}", xmax=None, fs_lab=17):
    yy = np.arange(len(labels))[::-1]; xmax = xmax or max(vals)
    ax.barh(yy, vals, color=colors, height=0.64)
    for y, v in zip(yy, vals):
        ax.text(v + xmax * 0.02, y, fmt.format(v), va="center", fontsize=19, weight="bold", color=INK)
    ax.set_yticks(yy); ax.set_yticklabels(labels, fontsize=fs_lab, color=TEXT)
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
    ax.set_xlim(0, xmax * 1.2)


# ---------- baselines (slot 430 x 260) ----------
fig, ax = plt.subplots(figsize=(pt(430), pt(260)), layout="constrained")
hbars(ax, ["Average\nspectrogram", "Oracle\n(told the word)", "Gesture2Voice"],
      [R["b_glob"], R["b_cls"], R["test_l1"]], [GRAY, GRAY, ACCENT])
ax.set_xlabel("error (L1) · lower is better")
save(fig, O("s_baselines.png"))

# ---------- training curve (slot 430 x 300) ----------
h = H["hist"]; ep = np.arange(1, len(h) + 1)
fig, ax = plt.subplots(figsize=(pt(430), pt(300)), layout="constrained")
ax.plot(ep, h[:, 0], color=GRAY, lw=2.4); ax.plot(ep, h[:, 1], color=GREEN)
for yv, lab in [(float(H["b_glob"]), "average"), (float(H["b_cls"]), "oracle")]:
    ax.axhline(yv, ls="--", color=MUTED, lw=1.5); ax.text(60, yv + 0.02, lab, ha="right", fontsize=16, color=MUTED)
ax.text(24, 0.62, "training", color=MUTED, fontsize=17, weight="bold")
ax.text(24, 0.53, "validation", color=GREEN, fontsize=17, weight="bold")
ax.set_xlabel("epoch"); ax.set_ylabel("error (L1)"); ax.set_ylim(0, 0.9)
save(fig, O("s_training.png"))

# ---------- target vs generated mel (slot 880 x 320) ----------
te = idx[2]
j = int(te[int(np.where(Y[te].numpy() == CLASSES.index("thanks"))[0][0])])
with torch.no_grad(): pm = model(X[j:j + 1])[0][0].numpy()
fig, ax = plt.subplots(1, 2, figsize=(pt(880), pt(320)), sharey=True, layout="constrained")
for a, img, ttl in ((ax[0], M[j].numpy(), 'Target: "thanks"'), (ax[1], pm, "Generated from eye & brow movement")):
    a.imshow(img, origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, 80], vmin=M[j].min(), vmax=M[j].max())
    a.set_title(ttl, loc="left", fontsize=20); a.set_xlabel("time (s)"); a.set_xlim(0, 1.0)
ax[0].set_ylabel("mel band")
save(fig, O("s_mel_compare.png"))

# ---------- vocoder attribution (slot 520 x 300) ----------
fig, ax = plt.subplots(figsize=(pt(520), pt(300)), layout="constrained")
hbars(ax, ["True spectrogram\n→ sound", "Generated\n(before vocoder)", "Generated\n→ sound"],
      [R["voc_true_all"], R["voc_novoc_all"], R["voc_gen_all"]], [GRAY, GREEN, ACCENT])
ax.set_xlabel("error vs. true speech (log units)")
save(fig, O("s_vocoder.png"))

# ---------- noise: two small multiples (slot 880 x 320) ----------
nz, acc, l1s = np.array(R["noise"]), np.array(R["noise_acc"]), np.array(R["noise_l1s"])
fig, ax = plt.subplots(1, 2, figsize=(pt(880), pt(320)), layout="constrained")
ax[0].plot(nz, acc, "o-", color=GREEN, ms=10, mec=BG, mew=2)
ax[0].axhline(0.125, ls="--", color=MUTED, lw=1.5); ax[0].text(3, 0.16, "chance", ha="right", fontsize=16, color=MUTED)
ax[0].set_ylim(0, 1.12); ax[0].set_title("Word accuracy", loc="left")
ax[0].annotate(f"{acc[nz == 1][0]:.2f}", (1, acc[nz == 1][0]), xytext=(1.25, 0.93), fontsize=20, weight="bold", color=INK)
ax[1].plot(nz, l1s, "o-", color=ORANGE, ms=10, mec=BG, mew=2)
ax[1].axhline(R["oracle_l1s"], ls="--", color=MUTED, lw=1.5)
ax[1].text(3, R["oracle_l1s"] - 0.045, "oracle", ha="right", fontsize=16, color=MUTED)
ax[1].set_ylim(0, 0.56); ax[1].set_title("Speech error (lower is better)", loc="left")
for a in ax: a.set_xticks([0, 0.5, 1, 1.5, 2, 3]); a.set_xlabel("added noise  (× signal's own spread)")
save(fig, O("s_noise.png"))

# ---------- ablation accuracy (slot 470 x 360) ----------
ab = R["ablation"]
names = [("all signals", "full (6ch, trained)"), ("no velocity", "gaze+blink+brow"),
         ("no eyelid", "full minus eyelid"), ("no brow", "full minus brow"), ("gaze only", "gaze only")]
fig, ax = plt.subplots(figsize=(pt(470), pt(360)), layout="constrained")
hbars(ax, [n for n, _ in names], [ab[k]["acc"] for _, k in names],
      [GREEN, GREEN, ORANGE, PURPLE, GRAY], fmt="{:.2f}", xmax=1.0, fs_lab=18)
ax.axvline(0.5, ls=":", color=MUTED, lw=1.6)
ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_xlabel("word accuracy (unseen test words)")
save(fig, O("s_ablation_acc.png"))

# ---------- confusion matrices (slot 880 x 340) ----------
ORDER = ["yes", "thanks", "no", "pain", "water", "tired", "help", "more"]
perm = [CLASSES.index(w) for w in ORDER]
fig, axs = plt.subplots(1, 3, figsize=(pt(880), pt(340)))
fig.subplots_adjust(left=0.075, right=0.995, top=0.90, bottom=0.21, wspace=0.06)
for a, (ttl, z) in zip(axs, [("gaze only", [2, 3, 4, 5]), ("no eyelid", [2]), ("no brow", [3])]):
    Xa = X.clone(); Xa[:, z, :] = 0
    with torch.no_grad(): p = model(Xa[te])[1].argmax(1).tolist()
    cm = np.zeros((8, 8), int)
    for yt, yp in zip(Y[te].tolist(), p): cm[perm.index(yt), perm.index(yp)] += 1
    a.imshow(cm, cmap="Greys", vmin=0, vmax=22)
    for r in range(8):
        for c_ in range(8):
            if cm[r, c_]: a.text(c_, r, cm[r, c_], ha="center", va="center", fontsize=12, color="white" if cm[r, c_] > 10 else INK)
    for s in range(0, 8, 2): a.add_patch(plt.Rectangle((s - .5, s - .5), 2, 2, fill=False, ec=ACCENT, lw=2.6))
    a.set_xticks(range(8)); a.set_xticklabels(ORDER, rotation=60, fontsize=13)
    a.set_yticks(range(8)); a.set_yticklabels(ORDER if a is axs[0] else [""] * 8, fontsize=13)
    a.set_title(f"{ttl}: {np.trace(cm) / cm.sum():.2f}", loc="left", fontsize=19)
    for sp in a.spines.values(): sp.set_visible(False)
    a.tick_params(length=0)
axs[0].set_ylabel("true word", fontsize=15); axs[1].set_xlabel("predicted word", fontsize=15)
save(fig, O("s_confusion.png"))
print("slide figures B written")
