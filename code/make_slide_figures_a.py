"""Slide-sized figures that do not need the trained model: data illustration,
preprocessing, and the explanatory diagrams. Each figure is created at the exact size of
its slot on the slide (see build_presentation.py), so font sizes are true slide points."""
import os, numpy as np
from scipy.signal import butter, sosfiltfilt
from matplotlib.patches import FancyBboxPatch
from slide_style import *

setup_mpl()
os.makedirs("slide_figs", exist_ok=True)
O = lambda n: os.path.join("slide_figs", n)

d = np.load("gesture2voice_ds.npz", allow_pickle=True)
S, Y, A = d["signals"], d["labels"], d["audio"].astype(np.float32) / 32767
CL = list(d["classes"]); FS = 30; t = np.arange(90) / FS


def clean_example(word):
    """first sample of `word` without a spurious extra blink (a clear teaching example)"""
    want = {"yes": 1, "thanks": 0}[word]
    for i in np.where(Y == CL.index(word))[0]:
        lid = S[i, 2]; peaks = ((lid[1:-1] > 0.4) & (lid[1:-1] >= lid[:-2]) & (lid[1:-1] >= lid[2:])).sum()
        if peaks == want: return i


# ---------- 1. same gaze, different word  (slot 560 x 380 pt) ----------
fig, ax = plt.subplots(2, 2, figsize=(pt(560), pt(380)), sharex=True, layout="constrained")
for col, w in enumerate(["yes", "thanks"]):
    i = clean_example(w)
    a = ax[0, col]; a.plot(t, S[i, 1], color=GAZE); a.set_ylim(-0.3, 1.65)
    a.set_title(f'"{w}"', fontsize=24, color=INK)
    a.text(0.03, 0.86, "gaze: centre → up → centre", transform=a.transAxes, color=GAZE, fontsize=15, weight="bold")
    b = ax[1, col]
    b.plot(t, S[i, 2], color=EYELID); b.plot(t, S[i, 3], color=BROW); b.set_ylim(-0.25, 1.4)
    sig = S[i, 2] if w == "yes" else S[i, 3]; k = int(np.argmax(sig))
    b.annotate("blink" if w == "yes" else "brow raise", (t[k], sig[k]), xytext=(t[k] + 0.25, 1.12),
               fontsize=18, weight="bold", color=EYELID if w == "yes" else BROW,
               arrowprops=dict(arrowstyle="-", color=MUTED, lw=1.2))
    b.set_xlabel("time (s)")
    for a_ in (a, b): a_.set_yticks([])
ax[0, 0].set_ylabel("gaze"); ax[1, 0].set_ylabel("eyelid / brow")
ax[1, 0].text(0.03, 0.86, "eyelid", transform=ax[1, 0].transAxes, color=EYELID, fontsize=15, weight="bold")
ax[1, 0].text(0.03, 0.70, "brow", transform=ax[1, 0].transAxes, color=BROW, fontsize=15, weight="bold")
save(fig, O("s_pair.png"))

# ---------- 2. preprocessing, movement side  (slot 428 x 320 pt) ----------
i0 = clean_example("yes")
sos = butter(3, 8.0, btype="low", fs=FS, output="sos")
gy_f = sosfiltfilt(sos, S[i0, 1]); vel = np.gradient(gy_f) * FS
fig, ax = plt.subplots(2, 1, figsize=(pt(428), pt(320)), sharex=True, layout="constrained")
ax[0].plot(t, S[i0, 1], color=GRAY, lw=2.2); ax[0].plot(t, gy_f, color=GAZE)
ax[0].text(0.60, 0.62, "raw", color=MUTED, fontsize=16, weight="bold", transform=ax[0].transAxes)
ax[0].text(0.60, 0.40, "8 Hz low-pass", color=GAZE, fontsize=16, weight="bold", transform=ax[0].transAxes)
ax[0].set_ylabel("gaze"); ax[0].set_yticks([])
ax[1].plot(t, vel, color=INK); ax[1].set_ylabel("velocity"); ax[1].set_yticks([]); ax[1].set_xlabel("time (s)")
ax[1].text(0.55, 0.78, "eye jumps = spikes", color=INK, fontsize=16, weight="bold", transform=ax[1].transAxes)
save(fig, O("s_preproc_move.png"))

# ---------- 3. preprocessing, speech side  (slot 428 x 320 pt) ----------
import librosa
m = librosa.feature.melspectrogram(y=A[i0], sr=16000, n_fft=512, hop_length=128, n_mels=80, fmin=0, fmax=8000, power=1.0)
lm = np.log(np.maximum(m, 1e-5))
fig, ax = plt.subplots(figsize=(pt(428), pt(320)), layout="constrained")
ax.imshow(lm, origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, 80], vmin=lm.max() - 9)
ax.set_xlabel("time (s)"); ax.set_ylabel("mel band"); ax.set_xlim(0, 0.75)
for x, lab in [(0.14, "i"), (0.33, "e"), (0.50, "s")]:
    ax.text(x, 72, lab, color="white", fontsize=24, weight="bold", ha="center")
save(fig, O("s_preproc_mel.png"))

# ---------- title-slide strip: real movement signals -> speech  (slot 290 x 330 pt, dark) ----------
DARK, SOFTL = INK, "#D6D2CB"
fig = plt.figure(figsize=(pt(290), pt(330)), facecolor=DARK)
rows = [(S[i0, 1], GAZE, "gaze"), (S[i0, 2], EYELID, "blink"), (S[i0, 3], BROW, "brow")]
for k, (sig, col, lab) in enumerate(rows):
    a = fig.add_axes([0.02, 0.86 - k * 0.12, 0.96, 0.10]); a.set_facecolor(DARK); a.axis("off")
    a.plot(t, sig, color=col, lw=2.4); a.set_xlim(-0.55, 3); a.set_ylim(-0.3, 1.1)   # same scale for all
    a.text(-0.5, 0.35, lab, color=col, fontsize=14, weight="bold", va="center")
ar = fig.add_axes([0, 0.43, 1, 0.07]); ar.axis("off"); ar.set_facecolor(DARK)
ar.text(0.5, 0.5, "↓", color=ORANGE, fontsize=26, weight="bold", ha="center", va="center")
a = fig.add_axes([0.02, 0.02, 0.96, 0.40])
a.imshow(lm, origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, 80], vmin=lm.max() - 9)
a.set_xlim(0, 0.75); a.axis("off")
a.text(0.72, 72, '"yes"', color="white", fontsize=16, weight="bold", ha="right")
fig.savefig(O("s_title_strip.png"), facecolor=DARK); plt.close(fig)


# ---------- diagram helpers ----------
def box(ax, x, y, w, h, title, sub="", fc=CARD, tc=INK, sc=TEXT, fs=19):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=12", fc=fc, ec="none"))
    ax.text(x + w / 2, y + h * (0.66 if sub else 0.5), title, ha="center", va="center", fontsize=fs, weight="bold", color=tc)
    if sub: ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=fs - 4, color=sc, linespacing=1.25)


def arr(ax, x0, y0, x1, y1, col=INK):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=2.4, color=col, mutation_scale=22))


def canvas_ax(wpt, hpt):
    fig = plt.figure(figsize=(pt(wpt), pt(hpt)))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, wpt); ax.set_ylim(0, hpt); ax.axis("off")
    return fig, ax


LIGHT = "#E9E4DB"

# ---------- 4. architecture  (slot 880 x 300 pt; diagram units = points) ----------
fig, ax = canvas_ax(880, 300)
y0, h = 120, 150
box(ax, 0, y0, 160, h, "Movement", "gaze, eyelid,\nbrow, velocity\n6 ch × 3 s", fc=GREEN_TINT)
box(ax, 195, y0, 180, h, "Encoder", "Conv1D → BiGRU\nreads the whole\ngesture", fc=INK, tc="white", sc="#D4D1CB")
box(ax, 410, y0, 200, h, "Attention", "161 queries: \"where\nshould this moment\nof speech look?\"", fc=INK, tc="white", sc="#D4D1CB")
box(ax, 645, y0, 105, h, "Mel", "80 bands\n× 161", fc=ORANGE_TINT)
box(ax, 785, y0, 95, h, "Audio", "Griffin-\nLim", fc=ORANGE, tc="white", sc="#FFE6D9")
for a, b in [(160, 195), (375, 410), (610, 645), (750, 785)]: arr(ax, a, y0 + h / 2, b, y0 + h / 2)
box(ax, 195, 5, 180, 78, "Word head", "helper classifier", fc=LIGHT, fs=17)
arr(ax, 285, y0, 285, 83)
ax.text(640, 45, "0.54 M parameters · trains on a laptop CPU", ha="center", fontsize=16, color=MUTED)
save(fig, O("s_arch.png"))

# ---------- 5. today vs this project  (slot 880 x 290 pt) ----------
fig, ax = canvas_ax(880, 290)
xs = [0, 180, 360, 540, 720]; w = 160
for x, lab in zip(xs, ["Eye / blink", "Pick letters\none by one", "Text", "Text-to-\nspeech", "Voice"]):
    box(ax, x, 172, w, 78, lab, fc=LIGHT, tc=TEXT, fs=18)
for a, b in zip(xs[:-1], xs[1:]): arr(ax, a + w, 211, b, 211, col=MUTED)
ax.text(0, 262, "TODAY  ·  a few words per minute", fontsize=17, color=MUTED, weight="bold")
box(ax, 0, 10, w, 86, "Gaze, blink,\nbrow", fc=GREEN_TINT, fs=19)
box(ax, 270, 10, 340, 86, "Gesture2Voice", fc=INK, tc="white", fs=23)
box(ax, 720, 10, w, 86, "Voice", fc=ORANGE, tc="white", fs=23)
arr(ax, w, 53, 270, 53); arr(ax, 610, 53, 720, 53)
ax.text(0, 110, "THIS PROJECT  ·  no spelling, no text, live", fontsize=17, color=ORANGE, weight="bold")
save(fig, O("s_today_vs_g2v.png"))

# ---------- 6. timeline  (slot 880 x 300 pt) ----------
A_, S_, D_ = GREEN, PURPLE, ORANGE
# every event is a numbered reference in the deck
ev = [(1980, "Formant\nsynthesizer [3]", S_), (1984, "Griffin-Lim [4]", S_), (2002, "Eye typing [5]", A_),
      (2003, "Blinks as\nclicks [6]", A_), (2010, "Silent speech\ninterfaces [8]", D_), (2015, "Hawking's tool\nopen-sourced [7]", A_),
      (2017, "Speech from\nlip video [10]", D_), (2018, "Wearable silent\nspeech [11]", D_), (2020, "Lip2Wav [12]", D_),
      (2023, "Brain implant\n→ speech [13]", D_)]
fig = plt.figure(figsize=(pt(880), pt(300))); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.set_xlim(-0.7, len(ev) - 0.3); ax.set_ylim(-2.75, 2.3)
ax.plot([-0.5, len(ev) - 0.5], [0, 0], color=RULE, lw=4, zorder=0)
for k, (yr, lab, col) in enumerate(ev):
    up = k % 2 == 0; y = 1 if up else -1
    ax.plot([k, k], [0, 0.5 * y], color=col, lw=2); ax.plot(k, 0, "o", ms=14, color=col, mec=BG, mew=2.5)
    ax.text(k, 0.58 * y, str(yr), ha="center", va="bottom" if up else "top", fontsize=20, weight="bold", color=INK)
    ax.text(k, 1.0 * y, lab, ha="center", va="bottom" if up else "top", fontsize=16.5, color=TEXT, linespacing=1.1)
for i, (lab, col) in enumerate([("assistive communication", A_), ("speech synthesis", S_), ("speech from non-acoustic signals", D_)]):
    ax.plot(-0.2 + i * 3.1, -2.55, "o", ms=14, color=col); ax.text(0.05 + i * 3.1, -2.55, lab, va="center", fontsize=17, color=TEXT)
save(fig, O("s_timeline.png"))
print("slide figures A written")
