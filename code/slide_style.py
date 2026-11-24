"""Shared visual system for the presentation: palette, fonts, matplotlib defaults.
Chart colours (teal-green, orange, purple) pass the dataviz validator all-pairs:
CVD dE >= 10.3, normal-vision dE >= 26.5, all >= 3:1 contrast. No blue, by request.
Figures are drawn at the exact size they occupy on the slide (inches = points / 72),
so a 17 pt font in a figure is 17 pt on the slide."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT_DIR = "C:/Windows/Fonts/"
FONTS = {"regular": "segoeui.ttf", "semibold": "seguisb.ttf", "bold": "segoeuib.ttf",
         "light": "segoeuil.ttf", "italic": "segoeuii.ttf"}

# ---- palette ----
BG = "#FAF7F2"        # slide background (warm off-white)
CARD = "#F0EBE3"      # card / panel surface
INK = "#202124"       # titles, primary text, dark slides (charcoal)
TEXT = "#3C3D42"      # body text
MUTED = "#7D7A74"     # captions, axes (warm grey)
RULE = "#DAD4CA"      # thin lines
GRAY = "#B3ADA3"      # baselines / context bars

GREEN, ORANGE, PURPLE = "#14967a", "#e2622b", "#8a4fc4"   # validated chart slots
ACCENT = ORANGE                                           # "the point" colour
GAZE, EYELID, BROW = GREEN, ORANGE, PURPLE                # one colour per modality, whole deck
GREEN_TINT, ORANGE_TINT, PURPLE_TINT = "#DDF0E9", "#FBE4D8", "#ECE2F6"

pt = lambda p: p / 72.0                                   # slide points -> figure inches


def setup_mpl():
    for f in FONTS.values():
        font_manager.fontManager.addfont(FONT_DIR + f)
    plt.rcParams.update({
        "font.family": "Segoe UI", "font.size": 17,
        "axes.titlesize": 19, "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.titlepad": 10,
        "axes.labelsize": 17, "axes.labelcolor": TEXT,
        "xtick.labelsize": 15, "ytick.labelsize": 15,
        "xtick.color": MUTED, "ytick.color": MUTED,
        "axes.edgecolor": RULE, "axes.linewidth": 1.2,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.facecolor": BG, "figure.facecolor": BG, "savefig.facecolor": BG,
        "axes.grid": False, "lines.linewidth": 3.0, "legend.frameon": False,
        "savefig.dpi": 200,
    })


def save(fig, name):
    # no bbox 'tight': the PNG must keep the exact slot size so fonts stay at their true point size
    fig.savefig(name)
    plt.close(fig)
