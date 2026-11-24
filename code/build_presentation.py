"""Builds deliverables/Gesture2Voice_Presentation.pdf (16:9, 960 x 540 pt).
Design: one idea per slide, big type (body 19-22 pt), one large figure per slide drawn at the
exact size it was rendered (see make_slide_figures_*.py), course links as tags.
Every number comes from results.json (parsed from the run logs by collect_results.py)."""
import json, os, re
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph, Frame, KeepInFrame
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
import slide_style as S

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("DECK_OUT", os.path.join(HERE, "..", "deliverables", "Gesture2Voice_Presentation.pdf"))
R = json.load(open(os.path.join(HERE, "results.json")))
FIG = lambda n: os.path.join(HERE, "slide_figs", n)

for name, f in [("Seg", "segoeui.ttf"), ("Seg-B", "segoeuib.ttf"), ("Seg-SB", "seguisb.ttf"),
                ("Seg-L", "segoeuil.ttf"), ("Seg-I", "segoeuii.ttf"), ("Seg-BI", "segoeuiz.ttf")]:
    pdfmetrics.registerFont(TTFont(name, S.FONT_DIR + f))
addMapping("Seg", 0, 0, "Seg"); addMapping("Seg", 1, 0, "Seg-B"); addMapping("Seg", 0, 1, "Seg-I"); addMapping("Seg", 1, 1, "Seg-BI")

hx = HexColor
BG, CARD, INK, TEXT, MUTED = hx(S.BG), hx(S.CARD), hx(S.INK), hx(S.TEXT), hx(S.MUTED)
ACC, GREEN, PURPLE, WHITE = hx(S.ORANGE), hx(S.GREEN), hx(S.PURPLE), hx("#FFFFFF")
SOFT = hx("#D6D2CB")            # light text on dark slides
RULE_C = hx(S.RULE)
W, H, M = 960, 540, 40          # page size, side margin
TOP = 446                       # top of the content area (title baseline at 466)
TOTAL = 18

st = lambda **k: ParagraphStyle("x", **{"fontName": "Seg", "textColor": TEXT, **k})
P_BODY = st(fontSize=21, leading=28, spaceAfter=14)
P_MID = st(fontSize=19, leading=25, spaceAfter=10)
P_CAP = st(fontSize=14, leading=18, textColor=MUTED)

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle("Gesture-to-Voice: speech directly from eye and face movement")
c.setAuthor("Yendluri Yasaswi (240150040)")
c.setSubject("DA3021 Multi-modal Data Processing and Learning - course project (Prof. Neeraj Kumar Sharma)")
page = [0]


def new_slide(title=None, section=None, dark=False):
    if page[0]: c.showPage()
    page[0] += 1
    c.setFillColor(INK if dark else BG); c.rect(0, 0, W, H, fill=1, stroke=0)
    if title is None: return
    c.setFillColor(ACC); c.setFont("Seg-B", 12.5); c.drawString(M, H - 38, section.upper())
    c.setFillColor(INK); c.setFont("Seg-B", 32); c.drawString(M, H - 74, title)
    c.setFillColor(MUTED); c.setFont("Seg", 10); c.drawRightString(W - M, 14, f"{page[0]} / {TOTAL}")
    c.drawString(M, 14, "Yendluri Yasaswi  ·  240150040  ·  DA3021 Multi-modal Data Processing and Learning")


def text(items, x, y, w, h, style=P_BODY):
    Frame(x, y, w, h, 0, 0, 0, 0, showBoundary=0).addFromList(
        [KeepInFrame(w, h, [Paragraph(t, style) for t in items], mode="shrink")], c)


def bullets(items, x, y, w, h, style=P_BODY):
    text([f"<font color='{S.ORANGE}'><b>›</b></font>&nbsp; {t}" for t in items], x, y, w, h, style)


def fig(name, x, y, w, h):
    """figures are rendered at exactly w x h points, so this draws them 1:1"""
    c.drawImage(ImageReader(FIG(name)), x, y, w, h, mask="auto")


def rbox(x, y, w, h, fill, r=14):
    c.setFillColor(fill); c.roundRect(x, y, w, h, r, fill=1, stroke=0)


def stat(x, y, w, h, big, label, col=ACC):
    rbox(x, y, w, h, CARD)
    c.setFillColor(col); c.setFont("Seg-B", 44); c.drawString(x + 18, y + h - 58, big)
    text([label], x + 18, y + 10, w - 30, h - 70, st(fontSize=17, leading=21))


def course_tag(label, x=M, y=36, w=W - 2 * M, h=44):
    rbox(x, y, w, h, hx(S.GREEN_TINT), r=h / 2 if h <= 50 else 14)
    c.setFillColor(GREEN); c.setFont("Seg-B", 12.5)
    if h <= 50:
        c.drawString(x + 20, y + h / 2 - 4.5, "FROM THE COURSE")
        text([label], x + 160, y + 6, w - 180, h - 12, st(fontSize=17, leading=21, textColor=INK))
    else:
        c.drawString(x + 18, y + h - 26, "FROM THE COURSE")
        text([label], x + 18, y + 10, w - 36, h - 44, st(fontSize=17, leading=22, textColor=INK))


def banner(t, x=M, y=36, w=W - 2 * M, h=70, fs=20):
    rbox(x, y, w, h, INK)
    lh = fs * 1.3                                   # single-line banners: centre the line vertically
    text([t], x + 24, y + (h - lh) / 2 - 1, w - 48, lh + 2, st(fontSize=fs, leading=lh, textColor=WHITE))


def arrow(x0, y, x1, col=MUTED):
    c.setStrokeColor(col); c.setFillColor(col); c.setLineWidth(2.4); c.line(x0, y, x1 - 9, y)
    p = c.beginPath(); p.moveTo(x1, y); p.lineTo(x1 - 12, y + 7); p.lineTo(x1 - 12, y - 7); p.close()
    c.drawPath(p, fill=1, stroke=0)


def num_dot(x, y, n, col=ACC, r=17):
    c.setFillColor(col); c.circle(x, y, r, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont("Seg-B", r); c.drawCentredString(x, y - r * 0.36, str(n))


# ============ 1. TITLE ============
new_slide(dark=True)
c.setFillColor(ACC); c.rect(M + 20, 380, 70, 6, fill=1, stroke=0)
fig("s_title_strip.png", W - M - 290, 150, 290, 330)       # real signals -> spectrogram
c.setFillColor(WHITE); c.setFont("Seg-B", 60); c.drawString(M + 20, 300, "Gesture-to-Voice")
c.setFillColor(SOFT); c.setFont("Seg-L", 28)
c.drawString(M + 20, 252, "Turning eye, blink and brow movements")
c.drawString(M + 20, 218, "directly into speech")
c.setFillColor(WHITE); c.setFont("Seg-SB", 24); c.drawString(M + 20, 136, "Yendluri Yasaswi")
c.setFillColor(SOFT); c.setFont("Seg", 18); c.drawString(M + 220, 136, "·   Roll no. 240150040")
c.setFillColor(hx("#A9A49C")); c.setFont("Seg", 16)
c.drawString(M + 20, 104, "DA3021  ·  Multi-modal Data Processing and Learning  ·  IIT Guwahati")
c.drawString(M + 20, 80, "Instructor: Prof. Neeraj Kumar Sharma  ·  November 2026")

# ============ 2. WHERE THE IDEA CAME FROM ============
new_slide("Where the idea came from", "Motivation")
steps = [("Speech can be generated",
          "In class we saw speech built from frequencies. <b>Why not give a voice to people whose vocal cords don't work?</b>"),
         ("I researched it",
          "It already exists: <b>silent speech interfaces</b> turn lip movement into speech [8–10]."),
         ("Then: Stephen Hawking",
          "A special case: he <b>couldn't even move his lips</b>. He picked letters one by one with a tiny face movement [7].")]
cw = (W - 2 * M - 2 * 18) / 3
for i, (head, body) in enumerate(steps):
    x = M + i * (cw + 18)
    rbox(x, 214, cw, 232, CARD)
    num_dot(x + 34, 412, i + 1)
    text([f"<b>{head}</b>"], x + 60, 392, cw - 74, 40, st(fontSize=19, leading=22, textColor=INK))
    text([body], x + 22, 226, cw - 40, 158, st(fontSize=19, leading=25))
    if i < 2: arrow(x + cw + 1, 330, x + cw + 17, col=ACC)
rbox(M, 36, W - 2 * M, 160, INK)
num_dot(M + 40, 160, 4)
c.setFillColor(hx("#FFB48F")); c.setFont("Seg-B", 19); c.drawString(M + 70, 153, "So the goal became")
text(["Recognise <b>eye, blink and brow patterns</b> and generate speech <b>automatically, live</b> — "
      "instead of going through a list of letters."], M + 28, 46, W - 2 * M - 56, 92,
     st(fontSize=25, leading=33, textColor=WHITE))

# ============ 3. THE PROBLEM ============
new_slide("The problem: today you have to spell", "Motivation")
fig("s_today_vs_g2v.png", M, 136, 880, 290)
text(["<b>Who it is for:</b> people with ALS, brainstem stroke or locked-in syndrome. "
      "They often lose speech and hands, but keep control of their <b>eyes, eyelids and brows</b>."],
     M, 36, W - 2 * M, 86, P_BODY)

# ============ 4. HISTORY ============
new_slide("Past and current work", "Historical & current perspective")
fig("s_timeline.png", M, 132, 880, 300)
banner("<b>The gap:</b> eye/brow movement → <b>speech directly</b> — not found in prior work", h=70, fs=23)

# ============ 5. COURSE MAP ============
new_slide("Built from the course", "Linking to course concepts")
cols = [("Multisensory\nperception", "McGurk effect [2], inverse effectiveness", "Add blink & brow to gaze"),
        ("Sampling &\nFourier", "Nyquist, filtering, convolution", "30 Hz signals, 8 Hz low-pass"),
        ("Time–\nfrequency", "STFT, spectrogram, phonetics", "Speech as a mel spectrogram"),
        ("Modelling", "loss, gradient descent", "Train the network"),
        ("Back to\nsound", "Griffin-Lim [4], source–filter", "Spectrogram → audio")]
cw = (W - 2 * M - 4 * 14) / 5
for i, (head, lect, mine) in enumerate(cols):
    x = M + i * (cw + 14)
    rbox(x, 36, cw, 410, CARD)
    c.setFillColor(ACC); c.rect(x + 18, 420, 36, 5, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Seg-B", 21)
    for k, line in enumerate(head.split("\n")): c.drawString(x + 18, 388 - k * 25, line)
    c.setFillColor(MUTED); c.setFont("Seg-B", 12); c.drawString(x + 18, 316, "IN THE LECTURES")
    text([lect], x + 18, 210, cw - 30, 100, st(fontSize=18, leading=23))
    c.setFillColor(GREEN); c.setFont("Seg-B", 12); c.drawString(x + 18, 180, "IN MY PROJECT")
    text([f"<b>{mine}</b>"], x + 18, 56, cw - 30, 118, st(fontSize=19, leading=24, textColor=INK))

# ============ 6. DATA ============
new_slide("Same eye movement, different word", "Key highlight 1 · the data")
fig("s_pair.png", M, 52, 560, 380)
text(["<b>No public dataset</b> pairs eye/brow gestures with intended words, so I <b>generated one</b>:",
      "<b>8 words × 100 variations = 800 examples</b>; 120 unseen ones for testing.",
      "Words come in <b>pairs with identical gaze</b>: only a blink or brow raise tells them apart."],
     626, 258, W - 626 - M, 186, st(fontSize=17, leading=21.5, spaceAfter=8))
stat(626, 152, 138, 100, f"{R['nm_gaze']:.2f}", "gaze only", hx(S.MUTED))
stat(776, 152, 144, 100, f"{R['nm_all']:.2f}", "+ blink + brow")
course_tag("Multisensory perception: one sense alone is ambiguous.", x=626, y=40, w=W - 626 - M, h=98)

# ============ 7. PREPROCESSING ============
new_slide("Preparing both signals", "Key highlight 2 · signal processing")
c.setFillColor(INK); c.setFont("Seg-B", 20)
c.drawString(M, 420, "Movement: clean it, add velocity"); c.drawString(492, 420, 'Speech: "yes" as a spectrogram')
fig("s_preproc_move.png", M, 92, 428, 320)
fig("s_preproc_mel.png", 492, 92, 428, 320)
course_tag("Sampling & Nyquist · Fourier filtering · STFT & spectrogram · phonetics")

# ============ 8. MODEL ============
new_slide("The model: Gesture2Voice", "Key highlight 3 · the model")
fig("s_arch.png", M, 140, 880, 300)
text(["<b>The tricky part:</b> 3 s of movement must become a 1.28 s word with no frame-by-frame match. "
      "Each moment of speech <b>learns where to look</b> in the movement (attention [14])."], M, 90, W - 2 * M, 54, P_MID)
course_tag("Modelling with a loss + gradient descent · temporal alignment of two modalities")

# ============ 9. BEATS THE ORACLE ============
new_slide("It beats an oracle that knows the word", "Key highlight 4 · result")
fig("s_baselines.png", M, 180, 430, 260)
fig("s_training.png", 490, 140, 430, 300)
text(["Error on 120 unseen test samples"], M, 146, 430, 26, P_CAP)
banner(f"<b>Why?</b> Movement also predicts speaking <b>timing</b>  ·  word accuracy <b>{R['test_acc']:.2f}</b>",
       h=70, fs=23)

# ============ 10. SOUND ============
new_slide("From eye movement to sound", "Key highlight 5 · result")
fig("s_mel_compare.png", M, 120, 880, 320)
rbox(M, 36, W - 2 * M, 72, CARD)
c.setFillColor(ACC); c.circle(M + 38, 72, 21, fill=1, stroke=0)
c.setFillColor(WHITE); p = c.beginPath(); p.moveTo(M + 32, 83); p.lineTo(M + 32, 61); p.lineTo(M + 50, 72); p.close(); c.drawPath(p, fill=1, stroke=0)
text(["Same structure and timing; the generated one is a bit blurrier. <b>Listen:</b> an unseen \"yes\", true vs. generated."],
     M + 74, 44, W - 2 * M - 92, 56, P_MID)

# ============ 11. VOCODER ============
new_slide("Where does the remaining error come from?", "Key highlight 6 · result")
fig("s_vocoder.png", M, 136, 520, 300)
text(["I measured the error <b>before and after</b> turning the spectrogram into sound.",
      f"The vocoder adds only <b>{R['voc_gen_all'] - R['voc_novoc_all']:.2f}</b>.",
      "So the blur comes from the <b>model</b>."], 600, 140, W - 600 - M, 300, P_BODY)
course_tag("Griffin-Lim phase recovery [4], from the spectrogram lectures")

# ============ 12. NOISE ============
new_slide("Robust to noisy sensors", "Key highlight 7 · robustness")
fig("s_noise.png", M, 126, 880, 320)
banner(f"<b>{R['noise_acc'][R['noise'].index(1.0)]:.2f}</b> accuracy with noise as large as the signal  ·  "
       "fades gradually, no collapse", h=70, fs=23)

# ============ 13. ABLATION ============
new_slide("Which signal carries the meaning?", "Key highlight 8 · switching signals off")
fig("s_ablation_acc.png", M, 70, 470, 360)
bullets(["Switching a signal off = a <b>failed sensor</b>.",
         "<b>Gaze only</b> falls to the 0.5 ceiling.",
         "Eyelid and brow each carry <b>a different half</b> of the words."], 550, 196, W - 550 - M, 240, P_BODY)
course_tag("Inverse effectiveness: when one signal fails, the others matter more.", x=550, y=40, w=W - 550 - M, h=128)

# ============ 14. CONFUSIONS ============
new_slide("What goes wrong — and a surprise", "Key highlight 9 · inside the errors")
fig("s_confusion.png", M, 104, 880, 340)
banner("<b>Surprise:</b> no brow → \"thanks\" heard as \"yes\"  ·  brow learned as <i>positive evidence</i>",
       y=30, h=66, fs=23)

# ============ 15. WHAT I LEARNED ============
new_slide("What I learned", "What I learned")
learned = [("Design the data around the question", "Look-alike gaze pairs turned \"multimodal helps\" into a number."),
           ("Baselines keep you honest", "The oracle showed the model was learning timing."),
           ("Attention solves alignment", "No frame-by-frame labels were needed."),
           ("Check prior work early", "It moved my project from lips to eyes and brows."),
           ("Compare like with like", "Two of my mistakes came from mismatched units.")]
gw, gh, gg = (W - 2 * M - 2 * 18) / 3, 196, 18          # 3 x 2 grid of cards
for i, (t1, t2) in enumerate(learned):
    x, y = M + (i % 3) * (gw + gg), 250 - (i // 3) * (gh + gg)
    rbox(x, y, gw, gh, CARD)
    num_dot(x + 34, y + gh - 34, i + 1, r=18)
    text([f"<font color='{S.INK}' size='22'><b>{t1}</b></font>", t2], x + 22, y + 14, gw - 40, gh - 68,
         st(fontSize=18, leading=24, spaceAfter=8))
x, y = M + 2 * (gw + gg), 250 - (gh + gg)
rbox(x, y, gw, gh, INK)
text(["<font color='#FFB48F'><b>The biggest lesson</b></font>",
      "Measure before you believe — every surprise in this project came from a careful check."],
     x + 22, y + 16, gw - 44, gh - 32, st(fontSize=21, leading=27, textColor=WHITE, spaceAfter=10))

# ============ 16. REFLECTIONS ============
new_slide("Reflections", "Reflections")
bw = (W - 2 * M - 20) / 2
for k, (head, col, items) in enumerate([
        ("What surprised me", ACC, [
            "It <b>beat an oracle</b> that was told the answer.",
            "<b>Velocity</b> doesn't change the word, but carries the timing.",
            "The <b>brow shortcut</b>: networks learn what is present.",
            "<b>My own mistakes</b>, found by measuring properly."]),
        ("Scope for improvement", GREEN, [
            "<b>Real recordings</b> from a webcam — my data is synthetic.",
            "<b>More words</b>: predict sounds, not 8 fixed words.",
            "<b>Clearer speech</b> with a neural vocoder.",
            "<b>The user's own voice</b>, in real time."])]):
    x = M + k * (bw + 20)
    rbox(x, 36, bw, 410, CARD)
    c.setFillColor(col); c.rect(x + 24, 414, 40, 5, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Seg-B", 25); c.drawString(x + 24, 382, head)
    bullets(items, x + 24, 50, bw - 46, 316, st(fontSize=23, leading=30, spaceAfter=20))

# ============ 17. SUMMARY + THANK YOU (professor's format: recap, links box, thank you) ============
new_slide("Summary", "Summary")
bullets(["<b>Idea:</b> eye, blink and brow movement → speech, with no spelling",
         "<b>Data:</b> 800 generated examples; look-alike gaze pairs",
         "<b>Model:</b> encoder + attention → spectrogram → Griffin-Lim",
         f"<b>Results:</b> beats the oracle · word accuracy {R['test_acc']:.2f} · robust to noise",
         "<b>Insight:</b> blink and brow carry the meaning gaze can't",
         "<b>Next:</b> real webcam recordings"], M, 150, W - 2 * M, 290, st(fontSize=21, leading=27, spaceAfter=7))
c.setFillColor(ACC); c.setFont("Seg-B", 24); c.drawRightString(W - M, 122, "Thank you!")
c.setStrokeColor(ACC); c.setLineWidth(2); c.roundRect(M, 36, W - 2 * M, 76, 10, fill=0, stroke=1)
cols3 = [("Code, notebook & results", "github.com/yasaswiyendluri/gesture-to-voice"),
         ("Student", "Yendluri Yasaswi · 240150040"),
         ("Course", "DA3021 · Prof. Neeraj Kumar Sharma")]
cw3 = [372, 222, 286]; x = M
for k, (h1, v) in enumerate(cols3):
    c.setFillColor(MUTED); c.setFont("Seg", 14); c.drawString(x + 18, 84, h1)
    c.setFillColor(INK); c.setFont("Seg-SB", 15); c.drawString(x + 18, 56, v)
    if k < 2:
        c.setStrokeColor(RULE_C); c.setLineWidth(1.2); c.line(x + cw3[k], 48, x + cw3[k], 100)
    x += cw3[k]
c.linkURL("https://github.com/yasaswiyendluri/gesture-to-voice", (M, 36, M + 372, 112), relative=0)

# ============ 18-19. REFERENCES ============
refs = [l.strip() for l in open(os.path.join(HERE, "..", "deliverables", "references.md"), encoding="utf-8")
        if re.match(r"^\d+\. ", l.strip())]
assert len(refs) == 16, len(refs)


def fmt(r):
    r = r.replace(" [v]", "").replace("&", "&amp;")
    r = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", r)
    r = re.sub(r"\*(.+?)\*", r"<i>\1</i>", r)
    r = re.sub(r"`(.+?)`", r"\1", r)
    num, rest = r.split(". ", 1)
    return f"<font color='{S.ORANGE}'><b>[{num}]</b></font> {rest}"


rs = st(fontSize=12.5, leading=15.5, spaceAfter=7)
new_slide("References", "References · papers, course material, tools")
text([fmt(r) for r in refs[:8]], M, 34, 430, TOP - 38, rs)
text([fmt(r) for r in refs[8:]], 490, 34, 430, TOP - 38, rs)

assert page[0] == TOTAL, page[0]
c.save()
print("wrote", os.path.abspath(OUT), "pages:", page[0])
