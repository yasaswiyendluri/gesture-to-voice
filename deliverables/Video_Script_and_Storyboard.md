# 10-Minute Video — Script & Storyboard
**Gesture-to-Voice** · Yendluri Yasaswi (240150040) · DA3021 Multi-modal Data Processing and Learning · Prof. Neeraj Kumar Sharma

**Target runtime: 9:30.** The brief says *strictly not more than 10 minutes*, so this leaves 30 s of slack.
**Pace:** about 140 words per minute (≈ 1,150 spoken words) plus a short audio demo.

---

## How to use this script
The brief asks you to *"avoid reading directly from the slides"* and to show *"your own understanding."* So:

- **The slides show the pictures; you explain them.** Each segment gives **talking points** first: the 2–3 things you must say. Then comes **sample wording** that fits the time.
- **Rehearse once with the sample wording, then record using only the talking points.** Your own words will sound like your own understanding, and that is what's graded.
- **Point at what you're talking about.** Each segment says where to point (cursor or laser).
- **Record slide by slide.** Pause the recorder between slides, so a mistake only costs one segment.

**Have open before recording:**
1. `deliverables/Gesture2Voice_Presentation.pdf`, full screen.
2. `deliverables/audio/resynth_yes_from_true_mel.wav` and `deliverables/audio/gen_yes_from_gesture.wav`, ready to play (slide 10).

**After recording:** check the length is under 10:00. Upload to YouTube as *Unlisted* (or to OneDrive), then **open the link in an incognito window** to confirm it plays without signing in.

---

## Timing map

| Slide | Title | Brief's section | Start | Length |
|---|---|---|---|---|
| 1 | Gesture-to-Voice | Title & introduce yourself | 0:00 | 0:20 |
| 2 | Where the idea came from | Motivation | 0:20 | 1:00 |
| 3 | The problem: today you have to spell | Motivation | 1:20 | 0:30 |
| 4 | Past and current work | Historical perspective | 1:50 | 0:40 |
| 5 | Built from the course | Course links | 2:30 | 0:35 |
| 6 | Same eye movement, different word | Key highlights | 3:05 | 0:40 |
| 7 | Preparing both signals | Key highlights | 3:45 | 0:25 |
| 8 | The model: Gesture2Voice | Key highlights | 4:10 | 0:35 |
| 9 | It beats an oracle that knows the word | Key highlights | 4:45 | 0:35 |
| 10 | From eye movement to sound (+ audio) | Key highlights | 5:20 | 0:40 |
| 11 | Where does the remaining error come from? | Key highlights | 6:00 | 0:25 |
| 12 | Robust to noisy sensors | Key highlights | 6:25 | 0:20 |
| 13 | Which signal carries the meaning? | Key highlights | 6:45 | 0:25 |
| 14 | What goes wrong — and a surprise | Key highlights | 7:10 | 0:30 |
| 15 | What I learned | What I learned | 7:40 | 0:35 |
| 16 | Reflections | Reflections (a) + (b) | 8:15 | 0:45 |
| 17 | Summary + Thank you | Summary | 9:00 | 0:20 |
| 18 | References | References | 9:20 | 0:10 |
| | **End** | | **9:30** | |

---

## Segments

### 0:00–0:20 · Slide 1 — Title
**Say:** your name, the course, the idea in one sentence.
> "Hi, I'm Yendluri Yasaswi, roll number 240150040, and this is my project for DA3021, Multi-modal Data Processing and Learning: Gesture-to-Voice. The idea: take the small movements a person can still make — where they look, when they blink, when they raise an eyebrow — and turn them directly into speech."

### 0:20–1:20 · Slide 2 — Where the idea came from
**Talking points:** (1) in class: speech can be generated, so why not help people whose vocal cords don't work? (2) researched it: silent speech interfaces already exist; (3) Hawking: the harder case, no lip movement at all; (4) the goal.
**Point at:** cards 1 → 2 → 3, then the dark box.
> "The idea started in class. We learned that speech is a signal we can actually *generate*, built up from frequencies. So I thought: why not use that to give a voice to people whose vocal cords don't work?
>
> When I researched it, I found that this already exists. Silent speech interfaces turn lip movement into speech.
>
> Then I remembered the professor's example: Stephen Hawking. His case is harder — he couldn't even move his lips. He picked letters one by one with a tiny face movement, and a computer read the text out.
>
> So my goal became: recognise *eye, blink and brow* patterns and generate speech automatically, live — without going through a list of letters."

### 1:20–1:50 · Slide 3 — The problem
**Point at:** the top row (keyboard), then the bottom row.
> "This is how today's systems work: look at a keyboard, pick letters one by one, build text, then text-to-speech. That's only a few words a minute. My project is the bottom row: gaze, blink and brow go in, and voice comes out. It's meant for people with ALS or locked-in syndrome, who often keep control of their eyes and brows after losing speech."

### 1:50–2:30 · Slide 4 — Past and current work
**Point at:** a few dots by colour, then the dark box.
> "Three threads lead here. In purple, speech synthesis: from 1980s formant synthesizers to today's neural vocoders. In green, assistive communication: eye typing, and blinks used as mouse clicks. In orange, the newest work: speech decoded from lip video and even brain implants. The gap I found: eye gestures become clicks or text, and lips become speech — but nothing goes from eye and brow movement *straight* to speech."

### 2:30–3:05 · Slide 5 — Built from the course
**Point at:** each column, left to right.
> "Every stage of my pipeline comes from a lecture. Multisensory perception, like the McGurk effect, explains why combining signals helps. Sampling and Fourier filtering clean the movement signals. The STFT and spectrograms represent the speech. Modelling with a loss and gradient descent trains the network. And Griffin-Lim turns the spectrogram back into sound."

### 3:05–3:45 · Slide 6 — Same eye movement, different word
**Point at:** the two identical green curves, then the orange blink vs. the purple brow raise, then 0.47 → 0.91.
> "I searched for a public dataset that pairs eye and brow gestures with the words a person means — there isn't one. So I generated one with a program: eight useful words — like yes, no, water, help and pain — each with 100 slightly different versions, so 800 examples, and I test on 120 the model has never seen. The key design choice is that words come in pairs with *identical* eye movement. 'Yes' and 'thanks' both look up and back down. The only difference is a blink for 'yes' and a brow raise for 'thanks'. So with gaze alone, even a simple classifier gets 0.47. Add the blink and brow, and it jumps to 0.91."

### 3:45–4:10 · Slide 7 — Preparing both signals
**Point at:** the grey vs. green line, the velocity spikes, then the spectrogram segments.
> "On the movement side, I low-pass filter the signals and add velocity, so each eye jump becomes a clear spike. On the speech side, each word becomes a mel spectrogram — you can see the three sounds of 'yes' as separate blocks."

### 4:10–4:45 · Slide 8 — The model
**Point at:** follow the boxes left to right; stop on "Attention".
> "The encoder reads the whole gesture. The tricky part is that three seconds of movement must become a 1.28-second word, with no frame-by-frame match. So I use attention: each moment of the output speech *learns where to look* in the movement. It outputs a spectrogram, and Griffin-Lim turns that into sound. It's about half a million parameters and trains on a laptop."

### 4:45–5:20 · Slide 9 — It beats an oracle
**Point at:** the three bars, then the green curve going below the "oracle" line.
> "To judge the error, I compared against two baselines: an average spectrogram, and an *oracle* that is told the correct word. My model, from movement only, gets 0.083 — better than the oracle. Why? Faster gestures came with faster speech, so the movement also tells the model the *timing*. And it gets every test word right."

### 5:20–6:00 · Slide 10 — From eye movement to sound (+ audio)
**Point at:** left vs. right spectrogram; then **play the two audio files**.
> "Here's an unseen 'thanks': the target on the left, and what the model generated from eye and brow movement on the right. Same structure and timing, just a bit blurrier. Now listen to an unseen 'yes'. First the true version… *(play resynth_yes_from_true_mel.wav)* …and now generated only from the movement… *(play gen_yes_from_gesture.wav)*."

### 6:00–6:25 · Slide 11 — Where the error comes from
**Point at:** the green bar, then the orange bar.
> "I wanted to know where the blur comes from, so I measured the error before and after turning the spectrogram into sound. The vocoder adds only 0.02. So the blur comes from the model, not from the vocoder."

### 6:25–6:45 · Slide 12 — Robust to noisy sensors
**Point at:** the flat part of the green line.
> "Real sensors are noisy, so I added noise at test time. Accuracy stays at 99% even when the noise is as large as the signal itself, and quality fades gradually instead of collapsing."

### 6:45–7:10 · Slide 13 — Which signal carries the meaning?
**Point at:** the bars from top to bottom.
> "Then I switched signals off, like a sensor failing. With gaze only, accuracy falls to the 0.5 ceiling. Removing the eyelid or the brow each costs a quarter of the words — they carry different halves of the meaning."

### 7:10–7:40 · Slide 14 — What goes wrong, and a surprise
**Point at:** the dark cells outside the diagonal, inside the orange boxes; then the right-hand matrix.
> "Inside the errors, every mistake stays within a look-alike pair. And here's the surprise: without the brow, 'thanks' is always heard as 'yes' — even though only 'yes' has a blink, so the model *could* have told them apart. It learned the brow as positive evidence, not the logic 'no blink means thanks'."

### 7:40–8:15 · Slide 15 — What I learned
**Talking points:** pick 3 cards and say them naturally, then the dark card.
> "What I learned: design the data around your question — that's what turned 'multimodal helps' into a number. Baselines keep you honest — the oracle is how I discovered the model learns timing. Checking prior work early changed my whole project from lips to eyes and brows. And the biggest lesson: measure before you believe."

### 8:15–9:00 · Slide 16 — Reflections
**Point at:** the left card, then the right.
> "What surprised me: beating an oracle that knew the answer; velocity not changing the word but carrying the timing; and the brow shortcut. Also my own mistakes — at first I blamed the vocoder, but I was comparing numbers in different units, and one plot used the wrong baseline. Measuring properly fixed both.
>
> For improvement, the biggest step is real recordings from a webcam, because my data is synthetic. After that: predicting sounds instead of eight fixed words, clearer speech with a neural vocoder, and eventually the user's own voice, in real time."

### 9:00–9:30 · Slides 17–18 — Summary, thank you & references
**Point at:** the bullets top to bottom, then the links box.
> "To sum up: eye, blink and brow movement can be turned straight into speech, with no spelling. Blink and brow carry the meaning that gaze alone can't, the model beats an oracle that knew the word, and it holds up under heavy noise. The next step is real webcam recordings. The code, notebook and results are on GitHub at the link shown. Thank you for watching — my references are on the last slide."

---

## If you run long or short
- **Over time:** shorten slide 4 to its last sentence (−20 s), and cut the velocity sentence on slide 16 (−5 s).
- **Under time:** on slide 13, add: *"Removing velocity barely changes accuracy — 0.97 — but doubles the speech error, because velocity carries timing."*

## Questions you might get, with honest answers
- **"Why synthetic data?"** I needed word pairs that are *provably* identical in gaze, so I could measure what the other signals add. Real recordings are the first item under future work.
- **"Isn't 100% accuracy suspicious?"** On clean synthetic data with eight words it's expected — even a nearest-mean classifier gets 0.95. The informative results are where it *fails*: noise and switched-off signals, which fail exactly as predicted.
- **"Did you check whether this already exists?"** Yes — lips-to-speech does (silent speech interfaces), which is why I moved to eyes and brows. I found eye gestures turned into clicks or text, but not straight into speech.
- **"Which parts did you do vs. the AI tool?"** Answer truthfully, in your own words. Reference [16] lists the tools used.

## Where every quoted number comes from
| Quote | Value | Log file |
|---|---|---|
| gaze only / + blink + brow (simple classifier) | 0.47 / 0.91 | `code/ms1_log.txt` |
| average / oracle / model error | 0.383 / 0.159 / 0.083 | `code/ms3_log.txt` |
| test word accuracy | 1.00 | `code/ms3_log.txt` |
| error before / after vocoder | 0.380 / 0.400 | `code/vocoder_log.txt` |
| accuracy with noise = signal spread | 0.99 | `code/ms5_log.txt` |
| gaze only / no eyelid / no brow / no velocity | 0.49 / 0.75 / 0.75 / 0.97 | `code/ms5_log.txt` |
| which words get confused | thanks→yes, help→more, pain→no, tired→water | `code/ablation_confusions_log.txt` |
