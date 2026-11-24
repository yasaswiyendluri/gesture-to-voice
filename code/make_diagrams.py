"""Presentation diagrams (not experimental results): pipeline/architecture and timeline."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, MUTED = "#1f2430", "#6b7280"
C_IN, C_ENC, C_DEC, C_OUT, C_AUX = "#dbeafe", "#e0e7ff", "#fce7f3", "#dcfce7", "#fef3c7"


def box(ax, x, y, w, h, title, sub, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=INK, lw=1.2))
    ax.text(x + w / 2, y + h * (0.64 if sub else 0.5), title, ha="center", va="center", fontsize=10.5, weight="bold", color=INK)
    ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=8.6, color=MUTED, linespacing=1.3)


def arrow(ax, x0, y0, x1, y1, label=None):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=1.4, color=INK, mutation_scale=14))
    if label:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.13, label, ha="center", fontsize=7.8, color=MUTED)


# ---------- architecture ----------
fig, ax = plt.subplots(figsize=(13, 4.2))
ax.set_xlim(0, 13); ax.set_ylim(0, 4.2); ax.axis("off")
W, H, Y0 = 1.85, 1.5, 1.9
xs = [0.1, 2.25, 4.4, 6.55, 8.7, 10.85]
specs = [
    ("Movement signals", "gaze x/y, eyelid, brow\n+ gaze velocity\n6 ch x 90 frames (30 Hz)", C_IN),
    ("Conv1D x2", "kernel 5, 64 filters\nlocal motion features\n(saccades, blinks)", C_ENC),
    ("BiGRU encoder", "hidden 64 per dir.\n90 x 128 memory\n+ mean/max pooling", C_ENC),
    ("Transformer decoder", "161 learned time queries\n2 layers, 4 heads\ncross-attn to movement", C_DEC),
    ("Mel head", "linear -> 80 mel bins\n161 frames (1.28 s)\nL1 loss", C_DEC),
    ("Griffin-Lim", "mel -> linear STFT\n60 phase iterations\n16 kHz waveform", C_OUT),
]
for x, (t, s, c) in zip(xs, specs):
    box(ax, x, Y0, W, H, t, s, c)
for a, b in zip(xs[:-1], xs[1:]):
    arrow(ax, a + W, Y0 + H / 2, b, Y0 + H / 2)
# auxiliary head from pooled encoder state
box(ax, 4.4, 0.15, W, 1.05, "Aux. word head", "8-way classifier\n0.1 x cross-entropy", C_AUX)
arrow(ax, 4.4 + W / 2, Y0, 4.4 + W / 2, 1.2)
ax.text(6.5, 4.0, "Gesture2Voice  (0.54 M parameters)  -  no text anywhere in the path",
        ha="center", fontsize=13, weight="bold", color=INK)
ax.text(12.9, 0.35, "speech audio out", ha="right", fontsize=9, color=MUTED, style="italic")
plt.tight_layout()
plt.savefig("diagram_architecture.png", dpi=170, bbox_inches="tight"); plt.close()

# ---------- conventional AAC vs this project ----------
fig, ax = plt.subplots(figsize=(13, 3.2))
ax.set_xlim(0, 13); ax.set_ylim(0, 3.2); ax.axis("off")
row = [("Eye / blink", C_IN), ("On-screen keyboard\nletter selection", C_AUX), ("Text", "#f3f4f6"), ("Text-to-speech", C_DEC), ("Voice", C_OUT)]
xs = [0.2, 2.75, 5.3, 7.85, 10.4]
for x, (t, c) in zip(xs, row):
    box(ax, x, 1.75, 2.2, 1.0, t, "", c)
for a, b in zip(xs[:-1], xs[1:]):
    arrow(ax, a + 2.2, 2.25, b, 2.25)
ax.text(0.2, 3.0, "Conventional gaze AAC: typing bottleneck (a few words per minute)", fontsize=11, color=MUTED, weight="bold")
row2 = [("Gaze + blink + brow", C_IN), ("Gesture2Voice model\n(movement -> mel)", C_ENC), ("Voice", C_OUT)]
xs2 = [0.2, 4.4, 10.4]
for x, (t, c) in zip(xs2, row2):
    box(ax, x, 0.1, 2.2 if x != 4.4 else 3.6, 1.0, t, "", c)
arrow(ax, 2.4, 0.6, 4.4, 0.6); arrow(ax, 8.0, 0.6, 10.4, 0.6, "no text step")
ax.text(0.2, 1.35, "This project: direct movement-to-speech", fontsize=11, color=INK, weight="bold")
plt.tight_layout()
plt.savefig("diagram_aac_vs_g2v.png", dpi=170, bbox_inches="tight"); plt.close()

# ---------- timeline ----------
A, S, D = "#2563eb", "#16a34a", "#db2777"   # assistive/AAC, synthesis, decoding
events = [
    (1980, "Klatt formant\nsynthesizer [17]", S), (1984, "Griffin-Lim\nphase recovery [16]", S),
    (1997, "Bauby dictates a\nbook by blinking [15]", A), (2002, "Eye typing review;\nDasher [5,6]", A),
    (2003, "BlinkLink &\nEyebrowClicker [7]", A), (2010, "Silent speech\ninterfaces [10]", D),
    (2016, "WaveNet [18]", S), (2017, "Vid2Speech:\nvideo->speech [3]", D),
    (2018, "Tacotron 2 [19];\nAlterEgo [12]", S), (2019, "Speech from\ncortex (ECoG) [13]", D),
    (2020, "Lip2Wav [4];\nHiFi-GAN [20]", D), (2023, "Speech + avatar\nneuroprosthesis [14]", D),
]
fig, ax = plt.subplots(figsize=(13, 3.6))
ax.set_xlim(-0.7, len(events) - 0.3); ax.set_ylim(-2.2, 2.2); ax.axis("off")
ax.plot([-0.5, len(events) - 0.5], [0, 0], color=INK, lw=2)
for k, (yr, lab, col) in enumerate(events):
    up = k % 2 == 0
    y = 1.0 if up else -1.0
    ax.plot([k, k], [0, y * 0.75], color=col, lw=1.2)
    ax.plot(k, 0, "o", color=col, ms=7)
    ax.text(k, y * 0.82 + (0.05 if up else -0.05), f"{yr}\n{lab}", ha="center",
            va="bottom" if up else "top", fontsize=8.3, color=INK, linespacing=1.15)
for i, (lab, col) in enumerate([("assistive / AAC", A), ("speech synthesis & vocoders", S),
                                ("decoding speech from non-acoustic signals", D)]):
    ax.plot(i * 3.6, -2.05, "o", color=col, ms=7)
    ax.text(i * 3.6 + 0.2, -2.05, lab, va="center", fontsize=9, color=MUTED)
plt.tight_layout()
plt.savefig("diagram_timeline.png", dpi=170, bbox_inches="tight"); plt.close()
print("diagrams written")
