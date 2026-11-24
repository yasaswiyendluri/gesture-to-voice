"""Builds deliverables/Gesture2Voice_Presentation.pdf (16:9, 960 x 540 pt).
Style follows the professor's own talk slides: white background, teal section title with a
lighter teal subheading, short dark bullets, figures beside the text, bolded takeaway lines,
and an orange "Thank you" box. Figures are drawn 1:1 at the size they were rendered
(make_slide_figures_*.py). Every number comes from results.json (parsed from the run logs)."""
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
WHITE, CARD, INK, TEXT, MUTED, RULE = hx("#FFFFFF"), hx(S.CARD), hx(S.INK), hx(S.TEXT), hx(S.MUTED), hx(S.RULE)
TEAL, TEAL_L, TEAL_T, ORANGE = hx(S.TEAL), hx(S.TEAL_LIGHT), hx(S.TEAL_TINT), hx(S.ORANGE)
W, H, M = 960, 540, 40           # page size, side margin
TOP = 425                        # top of the content area (below title + subheading)
TOTAL = 18

st = lambda **k: ParagraphStyle("x", **{"fontName": "Seg", "textColor": TEXT, **k})
P_BODY = st(fontSize=21, leading=28, spaceAfter=12)
P_MID = st(fontSize=19, leading=25, spaceAfter=9)
P_CAP = st(fontSize=14, leading=18, textColor=MUTED)

c = canvas.Canvas(OUT, pagesize=(W, H))
c.setTitle("Gesture-to-Voice: speech directly from eye and face movement")
c.setAuthor("Yendluri Yasaswi (240150040)")
c.setSubject("DA3021 Multi-modal Data Processing and Learning - course project (Prof. Neeraj Kumar Sharma)")
page = [0]


def new_slide(title=None, sub=None):
    """Professor's format: teal title, lighter teal subheading underneath."""
    if page[0]: c.showPage()
    page[0] += 1
    c.setFillColor(WHITE); c.rect(0, 0, W, H, fill=1, stroke=0)
    if title is None: return
    c.setFillColor(TEAL); c.setFont("Seg-SB", 36); c.drawString(M, H - 62, title)
    if sub:
        c.setFillColor(TEAL_L); c.setFont("Seg", 23); c.drawString(M + 2, H - 96, sub)
    c.setFillColor(hx("#B0B0B0")); c.setFont("Seg", 9.5)
    c.drawString(M, 12, "Yendluri Yasaswi  ·  240150040  ·  DA3021")
    c.drawRightString(W - M, 12, f"{page[0]}")


def text(items, x, y, w, h, style=P_BODY):
    Frame(x, y, w, h, 0, 0, 0, 0, showBoundary=0).addFromList(
        [KeepInFrame(w, h, [Paragraph(t, style) for t in items], mode="shrink")], c)


def bullets(items, x, y, w, h, style=P_BODY):
    """Round bullets with a hanging indent (wrapped lines align with the text, not the dot)."""
    ind = style.fontSize * 1.15
    bs = ParagraphStyle("b", parent=style, leftIndent=ind, bulletIndent=0, bulletFontName="Seg",
                        bulletFontSize=style.fontSize * 0.8, bulletColor=INK)
    flow = [Paragraph(t, bs, bulletText="●") for t in items]
    Frame(x, y, w, h, 0, 0, 0, 0, showBoundary=0).addFromList([KeepInFrame(w, h, flow, mode="shrink")], c)


def fig(name, x, y, w, h):
    c.drawImage(ImageReader(FIG(name)), x, y, w, h, mask="auto")


def rbox(x, y, w, h, fill, r=12, stroke=None):
    c.setFillColor(fill)
    if stroke is not None: c.setStrokeColor(stroke); c.setLineWidth(1.6)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1 if stroke is not None else 0)


def takeaway(t, x=M, y=36, w=W - 2 * M, h=46, fs=22):
    """Bolded key line, like the professor's 'confusion matrix is diagonally dominant'."""
    c.setFillColor(TEAL); c.rect(x, y, 6, h, fill=1, stroke=0)
    text([t], x + 20, y + (h - fs * 1.3) / 2 - 1, w - 24, fs * 1.3 + 2, st(fontSize=fs, leading=fs * 1.3, textColor=INK))


def course_tag(label, x=M, y=34, w=W - 2 * M, h=40):
    rbox(x, y, w, h, TEAL_T, r=10)
    c.setFillColor(TEAL); c.setFont("Seg-B", 12)
    if h <= 46:
        c.drawString(x + 16, y + h / 2 - 4.5, "FROM THE COURSE")
        text([label], x + 152, y + 4, w - 168, h - 8, st(fontSize=16, leading=20, textColor=INK))
    else:
        c.drawString(x + 16, y + h - 24, "FROM THE COURSE")
        text([label], x + 16, y + 8, w - 32, h - 38, st(fontSize=16, leading=20, textColor=INK))


def stat(x, y, w, h, big, label, col):
    rbox(x, y, w, h, CARD)
    c.setFillColor(col); c.setFont("Seg-B", 40); c.drawString(x + 16, y + h - 52, big)
    text([label], x + 16, y + 8, w - 26, h - 62, st(fontSize=15, leading=18))


def num_dot(x, y, n, r=16, col=TEAL):
    c.setFillColor(col); c.circle(x, y, r, fill=1, stroke=0)
    c.setFillColor(WHITE); c.setFont("Seg-B", r); c.drawCentredString(x, y - r * 0.36, str(n))


def arrow(x0, y, x1, col=TEAL):
    c.setStrokeColor(col); c.setFillColor(col); c.setLineWidth(2.4); c.line(x0, y, x1 - 9, y)
    p = c.beginPath(); p.moveTo(x1, y); p.lineTo(x1 - 12, y + 7); p.lineTo(x1 - 12, y - 7); p.close()
    c.drawPath(p, fill=1, stroke=0)


# ===================== 1. TITLE (layout of the professor's title slide) =====================
new_slide()
c.setFillColor(TEAL); c.setFont("Seg-SB", 58); c.drawString(M, 420, "Gesture-to-Voice:")
text(["turning <b>eye, blink</b> and <b>brow movements</b><br/>directly into <b>speech</b>"],
     M + 535, 404, 360, 72, st(fontSize=23, leading=29, textColor=TEAL))
fig("s_title_strip.png", M, 186, 880, 190)
c.setStrokeColor(hx("#9A9A9A")); c.setLineWidth(1); c.line(M + 60, 160, W - M - 60, 160)
c.setFillColor(hx("#666666")); c.setFont("Seg-SB", 18); c.drawString(M, 126, "DA3021 · Multi-modal Data Processing and Learning")
c.setFillColor(INK); c.setFont("Seg", 18); c.drawString(M, 98, "Yendluri Yasaswi  ·  Roll no. 240150040")
c.setFont("Seg", 15); c.setFillColor(hx("#555555")); c.drawString(M, 74, "Course project · November 2026")
c.setStrokeColor(hx("#9A9A9A")); c.line(640, 70, 640, 140)
c.setFillColor(INK); c.setFont("Seg", 17)
c.drawString(660, 122, "Instructor:"); c.drawString(660, 99, "Prof. Neeraj Kumar Sharma")
c.drawString(660, 76, "IIT Guwahati")

# ===================== 2. MOTIVATION =====================
new_slide("Motivation", "Where the idea came from")
steps = [("Speech can be generated",
          "In class we saw speech built from frequencies. Why not give a voice to people whose <b>vocal cords don't work</b>?"),
         ("I researched it",
          "It already exists: <b>silent speech interfaces</b> turn lip movement into speech [8–10]."),
         ("Then: Stephen Hawking",
          "A harder case: he <b>couldn't even move his lips</b>. He picked letters one by one [7].")]
cw = (W - 2 * M - 2 * 22) / 3
for i, (head, body) in enumerate(steps):
    x = M + i * (cw + 22)
    rbox(x, 196, cw, 222, CARD)
    num_dot(x + 32, 386, i + 1)
    text([f"<b>{head}</b>"], x + 56, 372, cw - 66, 30, st(fontSize=18, leading=21, textColor=INK))
    text([body], x + 20, 208, cw - 36, 150, st(fontSize=19, leading=25))
    if i < 2: arrow(x + cw + 2, 307, x + cw + 20)
rbox(M, 36, W - 2 * M, 140, TEAL_T, r=14)
c.setFillColor(TEAL); c.setFont("Seg-SB", 20); c.drawString(M + 24, 146, "So the goal became")
text(["Recognise <b>eye, blink and brow patterns</b> and generate speech <b>automatically, live</b> — "
      "no more going through a list of letters."], M + 24, 46, W - 2 * M - 48, 88, st(fontSize=24, leading=31, textColor=INK))

# ===================== 3. PROBLEM =====================
new_slide("Motivation", "Today, you have to spell")
fig("s_today_vs_g2v.png", M, 122, 880, 290)
bullets(["For people with <b>ALS or locked-in syndrome</b>: they often keep eye, eyelid and brow control after losing speech"],
        M, 34, W - 2 * M, 66, P_MID)

# ===================== 4. HISTORY =====================
new_slide("Background", "Past and current work")
fig("s_timeline.png", M, 104, 880, 300)
takeaway("<b>Gap:</b> eye/brow movement → <b>speech directly</b> — not found in prior work", y=40)

# ===================== 5. COURSE MAP =====================
new_slide("Background", "Built from the course")
cols = [("Multisensory\nperception", "McGurk effect [2], inverse effectiveness", "Add blink & brow to gaze"),
        ("Sampling &\nFourier", "Nyquist, filtering, convolution", "30 Hz signals, 8 Hz low-pass"),
        ("Time–\nfrequency", "STFT, spectrogram, phonetics", "Speech as a mel spectrogram"),
        ("Modelling", "loss, gradient descent", "Train the network"),
        ("Back to\nsound", "Griffin-Lim [4], source–filter", "Spectrogram → audio")]
cw = (W - 2 * M - 4 * 14) / 5
for i, (head, lect, mine) in enumerate(cols):
    x = M + i * (cw + 14)
    rbox(x, 34, cw, 384, CARD)
    c.setFillColor(TEAL); c.setFont("Seg-SB", 21)
    for k, line in enumerate(head.split("\n")): c.drawString(x + 16, 384 - k * 25, line)
    c.setFillColor(MUTED); c.setFont("Seg-B", 11.5); c.drawString(x + 16, 314, "IN THE LECTURES")
    text([lect], x + 16, 214, cw - 28, 94, st(fontSize=17.5, leading=22))
    c.setFillColor(TEAL); c.setFont("Seg-B", 11.5); c.drawString(x + 16, 186, "IN MY PROJECT")
    text([f"<b>{mine}</b>"], x + 16, 50, cw - 28, 130, st(fontSize=19, leading=24, textColor=INK))

# ===================== 6. DATA =====================
new_slide("Dataset", "Same eye movement, different word")
fig("s_pair.png", 360, 38, 560, 380)
bullets(["No public dataset exists, so I <b>generated one</b>",
         "<b>8 words</b> × 100 variations = 800",
         "<b>120 unseen</b> for testing",
         "Word pairs share the <b>same gaze</b>"], M, 214, 310, 206, st(fontSize=19, leading=24, spaceAfter=9))
stat(M, 124, 146, 90, f"{R['nm_gaze']:.2f}", "gaze only", hx(S.MUTED))
stat(M + 160, 124, 150, 90, f"{R['nm_all']:.2f}", "+ blink + brow", ORANGE)
course_tag("Multisensory perception: one sense alone is ambiguous", x=M, y=34, w=310, h=80)

# ===================== 7. PREPROCESSING =====================
new_slide("Dataset", "Preparing both signals")
c.setFillColor(INK); c.setFont("Seg-SB", 18)
c.drawString(M, 404, "Movement: clean it, add velocity"); c.drawString(492, 404, 'Speech: "yes" as a spectrogram')
fig("s_preproc_move.png", M, 78, 428, 320)
fig("s_preproc_mel.png", 492, 78, 428, 320)
course_tag("Sampling & Nyquist · Fourier filtering · STFT & spectrogram · phonetics", y=30, h=40)

# ===================== 8. MODEL =====================
new_slide("Method", "The Gesture2Voice model")
fig("s_arch.png", M, 122, 880, 300)
text(["<b>The tricky part:</b> 3 s of movement must become a 1.28 s word, with no frame-by-frame match. "
      "Each moment of speech <b>learns where to look</b> (attention [14])."], M, 76, W - 2 * M, 50, st(fontSize=18, leading=23))
course_tag("Modelling with a loss + gradient descent · temporal alignment of two modalities", y=30, h=40)

# ===================== 9. ORACLE =====================
new_slide("Results", "It beats an oracle that knows the word")
fig("s_baselines.png", M, 164, 430, 260)
fig("s_training.png", 490, 124, 430, 300)
text(["Error on 120 unseen test words"], M, 128, 430, 24, P_CAP)
takeaway(f"<b>Why?</b> Movement also predicts speaking <b>timing</b>  ·  word accuracy <b>{R['test_acc']:.2f}</b>", y=40)

# ===================== 10. SOUND =====================
new_slide("Results", "From eye movement to sound")
fig("s_mel_compare.png", M, 102, 880, 320)
rbox(M, 32, W - 2 * M, 58, TEAL_T, r=12)
c.setFillColor(ORANGE); c.circle(M + 32, 61, 18, fill=1, stroke=0)
c.setFillColor(WHITE); p = c.beginPath(); p.moveTo(M + 27, 70); p.lineTo(M + 27, 52); p.lineTo(M + 42, 61); p.close(); c.drawPath(p, fill=1, stroke=0)
text(["Same structure and timing, a bit blurrier.  <b>Listen:</b> an unseen \"yes\", true vs. generated"],
     M + 64, 42, W - 2 * M - 80, 38, st(fontSize=18, leading=22, textColor=INK))

# ===================== 11. VOCODER =====================
new_slide("Results", "Where does the remaining error come from?")
fig("s_vocoder.png", M, 104, 520, 300)
bullets(["Measured <b>before and after</b> turning the spectrogram into sound",
         f"The vocoder adds only <b>{R['voc_gen_all'] - R['voc_novoc_all']:.2f}</b>",
         "So the blur comes from the <b>model</b>"], 590, 120, W - 590 - M, 290, P_BODY)
course_tag("Griffin-Lim phase recovery [4], from the spectrogram lectures", y=30, h=40)

# ===================== 12. NOISE =====================
new_slide("Results", "Robust to noisy sensors")
fig("s_noise.png", M, 100, 880, 320)
takeaway(f"<b>{R['noise_acc'][R['noise'].index(1.0)]:.2f}</b> accuracy with noise as large as the signal  ·  "
         "fades gradually, no collapse", y=36)

# ===================== 13. ABLATION =====================
new_slide("Results", "Which signal carries the meaning?")
fig("s_ablation_acc.png", M, 56, 470, 360)
bullets(["Switching a signal off = a <b>failed sensor</b>",
         "<b>Gaze only</b> falls to the 0.5 ceiling",
         "Eyelid and brow each carry <b>a different half</b> of the words"], 550, 182, W - 550 - M, 236, P_BODY)
course_tag("Inverse effectiveness: when one signal fails, the others matter more", x=550, y=56, w=W - 550 - M, h=110)

# ===================== 14. CONFUSIONS =====================
new_slide("Results", "What goes wrong — and a surprise")
fig("s_confusion.png", M, 84, 880, 340)
takeaway("<b>Surprise:</b> no brow → \"thanks\" heard as \"yes\"  ·  brow learned as <i>positive evidence</i>", y=30)

# ===================== 15. WHAT I LEARNED =====================
new_slide("What I learned")
learned = [("Design the data around the question", "Look-alike gaze pairs turned \"multimodal helps\" into a number."),
           ("Baselines keep you honest", "The oracle showed the model was learning timing."),
           ("Attention solves alignment", "No frame-by-frame labels were needed."),
           ("Check prior work early", "It moved my project from lips to eyes and brows."),
           ("Compare like with like", "Two of my mistakes came from mismatched units.")]
gw, gh, gg = (W - 2 * M - 2 * 18) / 3, 188, 18
for i, (t1, t2) in enumerate(learned):
    x, y = M + (i % 3) * (gw + gg), 248 - (i // 3) * (gh + gg)
    rbox(x, y, gw, gh, CARD)
    num_dot(x + 32, y + gh - 32, i + 1)
    text([f"<font color='{S.INK}' size='21'><b>{t1}</b></font>", t2], x + 20, y + 14, gw - 36, gh - 64,
         st(fontSize=18, leading=23, spaceAfter=8))
x, y = M + 2 * (gw + gg), 248 - (gh + gg)
rbox(x, y, gw, gh, TEAL_T)
text([f"<font color='{S.TEAL}'><b>The biggest lesson</b></font>",
      "Measure before you believe — every surprise came from a careful check."],
     x + 20, y + 16, gw - 40, gh - 32, st(fontSize=20, leading=26, textColor=INK, spaceAfter=10))

# ===================== 16. REFLECTIONS =====================
new_slide("Reflections")
bw = (W - 2 * M - 40) / 2
for k, (head, items) in enumerate([
        ("What surprised me", [
            "It <b>beat an oracle</b> that was told the answer",
            "<b>Velocity</b> doesn't change the word, but carries the timing",
            "The <b>brow shortcut</b>: networks learn what is present",
            "<b>My own mistakes</b>, found by measuring properly"]),
        ("Scope for improvement", [
            "<b>Real recordings</b> from a webcam (data is synthetic)",
            "<b>More words</b>: predict sounds, not 8 fixed words",
            "<b>Clearer speech</b> with a neural vocoder",
            "<b>The user's own voice</b>, in real time"])]):
    x = M + k * (bw + 40)
    c.setFillColor(TEAL_L); c.setFont("Seg", 24); c.drawString(x, 410, head)
    bullets(items, x, 40, bw, 350, st(fontSize=21, leading=27, spaceAfter=18))

# ===================== 17. SUMMARY + THANK YOU (professor's closing format) =====================
new_slide("Summary")
bullets(["<b>Idea:</b> eye, blink and brow movement → speech, no spelling",
         "<b>Data:</b> 800 generated examples with look-alike gaze pairs",
         "<b>Model:</b> encoder + attention → spectrogram → Griffin-Lim",
         f"<b>Results:</b> beats the oracle · word accuracy {R['test_acc']:.2f} · robust to noise",
         "<b>Insight:</b> blink and brow carry what gaze alone can't",
         "<b>Next:</b> real webcam recordings"], M, 150, W - 2 * M, 300, st(fontSize=21, leading=27, spaceAfter=7))
c.setFillColor(ORANGE); c.setFont("Seg", 24); c.drawRightString(W - M, 122, "Thank you!")
c.setStrokeColor(ORANGE); c.setLineWidth(2.2); c.rect(M, 36, W - 2 * M, 76, fill=0, stroke=1)
cols3 = [("Code, notebook & results", "github.com/yasaswiyendluri/gesture-to-voice"),
         ("Student", "Yendluri Yasaswi · 240150040"),
         ("Course", "DA3021 · Prof. Neeraj Kumar Sharma")]
cw3 = [372, 222, 286]; x = M
for k, (h1, v) in enumerate(cols3):
    c.setFillColor(MUTED); c.setFont("Seg", 15); c.drawString(x + 18, 84, h1)
    c.setFillColor(INK); c.setFont("Seg", 15.5); c.drawString(x + 18, 56, v)
    if k < 2:
        c.setStrokeColor(hx("#555555")); c.setLineWidth(1.2); c.line(x + cw3[k], 48, x + cw3[k], 100)
    x += cw3[k]
c.linkURL("https://github.com/yasaswiyendluri/gesture-to-voice", (M, 36, M + 372, 112), relative=0)

# ===================== 18. REFERENCES =====================
refs = [l.strip() for l in open(os.path.join(HERE, "..", "deliverables", "references.md"), encoding="utf-8")
        if re.match(r"^\d+\. ", l.strip())]
assert len(refs) == 16, len(refs)


def fmt(r):
    r = r.replace(" [v]", "").replace("&", "&amp;")
    r = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", r)
    r = re.sub(r"\*(.+?)\*", r"<i>\1</i>", r)
    r = re.sub(r"`(.+?)`", r"\1", r)
    num, rest = r.split(". ", 1)
    return f"<font color='{S.TEAL}'><b>[{num}]</b></font> {rest}"


rs = st(fontSize=12.5, leading=15.5, spaceAfter=7)
new_slide("References")
text([fmt(r) for r in refs[:8]], M, 30, 430, TOP - 2, rs)
text([fmt(r) for r in refs[8:]], 490, 30, 430, TOP - 2, rs)

assert page[0] == TOTAL, page[0]
c.save()
print("wrote", os.path.abspath(OUT), "pages:", page[0])
