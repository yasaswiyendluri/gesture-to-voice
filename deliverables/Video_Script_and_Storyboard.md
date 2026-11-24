# Video Script — Gesture-to-Voice
Yendluri Yasaswi (240150040) · DA3021 Multi-modal Data Processing and Learning · Prof. Neeraj Kumar Sharma

**Length:** about 9 minutes (the limit is 10, so there's room to breathe).

**How to use this**
- This is written the way you'd *talk*, not the way you'd write. Say it in your own words; the lines are just there so you're never stuck.
- Each slide has a **"Show"** line telling you where to point, then what to say.
- Pause the recording between slides if you need to. Nobody minds a short cut.
- Before recording, open the PDF full-screen and keep the two audio files ready (`deliverables/audio/`) for slide 10.

---

## Timing at a glance

| Slide | What's on it | Start | About |
|---|---|---|---|
| 1 | Title | 0:00 | 20 s |
| 2 | Motivation — where the idea came from | 0:20 | 60 s |
| 3 | Motivation — today, you have to spell | 1:20 | 25 s |
| 4 | Background — past and current work | 1:45 | 35 s |
| 5 | Background — built from the course | 2:20 | 35 s |
| 6 | Dataset — same eye movement, different word | 2:55 | 40 s |
| 7 | Dataset — preparing both signals | 3:35 | 25 s |
| 8 | Method — the model | 4:00 | 35 s |
| 9 | Results — beats the oracle | 4:35 | 35 s |
| 10 | Results — eye movement to sound (play audio) | 5:10 | 40 s |
| 11 | Results — where the error comes from | 5:50 | 25 s |
| 12 | Results — noisy sensors | 6:15 | 20 s |
| 13 | Results — which signal matters | 6:35 | 25 s |
| 14 | Results — what goes wrong | 7:00 | 30 s |
| 15 | What I learned | 7:30 | 35 s |
| 16 | Reflections | 8:05 | 40 s |
| 17 | Summary + thank you | 8:45 | 20 s |
| 18 | References | 9:05 | 5 s |

---

## 1 · Title  (0:00)
**Show:** the signal strip in the middle — gaze, blink, brow, then the spectrogram.

> Hi, I'm Yendluri Yasaswi, roll number 240150040, and this is my project for DA3021.
> It's called Gesture-to-Voice. The idea is simple: take small eye movements — like where you look, a blink, raising your eyebrows — and turn them straight into speech.

## 2 · Motivation — where the idea came from  (0:20)
**Show:** box 1, then 2, then 3, then the goal at the bottom.

> So this actually started in class. When we were doing speech signals, I realised — speech is just a signal, and we can generate it artificially. So I thought, why not use that for people whose vocal cords don't work?
>
> Then I looked it up, and… that already exists. There's a whole area called silent speech interfaces, where lip movements get turned into speech.
>
> But then I remembered the example our professor gave — Stephen Hawking. He couldn't even move his lips. He had to pick letters one by one, and a computer read it out.
>
> So that became my goal: can we recognise eye, blink and brow patterns and make speech directly, live — without going through letters?

## 3 · Motivation — today, you have to spell  (1:20)
**Show:** the top row, then the bottom row.

> This is how it works today. You look at a keyboard, pick letters, build text, and then text-to-speech reads it. That's only a few words a minute.
> What I'm trying is the bottom row — eye, blink and brow go in, voice comes out. No spelling in between.

## 4 · Background — past and current work  (1:45)
**Show:** run along the timeline, then the "Gap" line.

> A quick look at what's been done. In purple, speech synthesis — from old formant synthesisers to Griffin-Lim, which I actually use. In green, assistive tools — eye typing, and blinks used as mouse clicks. And in orange, newer work that makes speech from lip videos and even brain implants.
> What I couldn't find is something that goes from eye and brow movement *straight* to speech. That's the gap.

## 5 · Background — built from the course  (2:20)
**Show:** go across the five columns.

> And honestly, almost every part of this comes from our lectures. Multisensory perception — like the McGurk effect — is why combining signals helps. Sampling and Fourier filtering clean up the movement. The spectrogram represents the speech. Gradient descent trains the model. And Griffin-Lim turns it back into sound.

## 6 · Dataset — same eye movement, different word  (2:55)
**Show:** the two green gaze curves, then the orange blink and purple brow raise, then 0.47 and 0.91.

> There's no dataset out there that pairs eye gestures with words — I checked — so I made one with a program. Eight useful words like yes, no, water, help, pain. A hundred versions of each, so 800 in total, and 120 kept aside for testing.
>
> The trick is: I made words come in pairs with the *same* eye movement. "Yes" and "thanks" both look up and back down. The only difference — "yes" has a blink, "thanks" has a brow raise.
> So if you only use gaze, you get 0.47. Add blink and brow, and it jumps to 0.91. That's the whole point of using more than one signal.

## 7 · Dataset — preparing both signals  (3:35)
**Show:** the grey vs green line, the velocity spikes, then the spectrogram blocks.

> On the movement side, I smooth the signal with a low-pass filter and add velocity — so each quick eye jump shows up as a spike.
> On the speech side, the word becomes a spectrogram. You can actually see the three sounds of "yes" as three blocks.

## 8 · Method — the model  (4:00)
**Show:** follow the boxes left to right; stop on "Attention".

> The model reads the whole gesture first. Then the tricky bit: three seconds of movement has to become a word that's about one second long, and they don't line up frame by frame.
> So I use attention — every moment of the output speech learns *where to look* in the movement. That gives a spectrogram, and Griffin-Lim turns it into sound. It's small — it trains on my laptop.

## 9 · Results — it beats the oracle  (4:35)
**Show:** the three bars, then the green curve dropping below "oracle".

> To check if it's any good, I compared it with two baselines. One just outputs the average spectrogram. The other is an "oracle" — it's *told* the right word and outputs that word's average.
> My model, using only movement, does better than the oracle — 0.083 versus 0.159. Why? Because faster gestures came with faster speech, so the movement also tells it the timing. And it got every test word right.

## 10 · Results — from eye movement to sound  (5:10)
**Show:** left vs right spectrogram. Then **play the two audio files**.

> Here's a test word, "thanks". Left is the real one, right is what the model made from eye and brow movement. Same shape, same timing — just a bit blurry.
> Let me play one. This is "yes" from the real spectrogram… *(play resynth_yes_from_true_mel.wav)* …and this is "yes" made only from the movement… *(play gen_yes_from_gesture.wav)*.

## 11 · Results — where the error comes from  (5:50)
**Show:** the green bar, then the orange bar.

> I wanted to know where that blur comes from, so I measured the error before and after turning the spectrogram into sound. The vocoder only adds 0.02. So the blur is from the model, not the vocoder.

## 12 · Results — noisy sensors  (6:15)
**Show:** the flat part of the green line.

> Real sensors are noisy, so I added noise on purpose. Even when the noise is as big as the signal itself, it still gets 99% of words right. It gets worse slowly, not all at once.

## 13 · Results — which signal matters  (6:35)
**Show:** the bars, top to bottom.

> Then I switched signals off, one at a time — like a sensor breaking. With only gaze, it drops to about half. Taking away the blink or the brow each loses a quarter of the words. So each of them carries its own part of the meaning.

## 14 · Results — what goes wrong  (7:00)
**Show:** the dark squares inside the orange boxes; then the right-hand grid.

> If you look at the mistakes, they're always inside those look-alike pairs. And here's what surprised me: without the brow, "thanks" is always heard as "yes" — even though "yes" has a blink and "thanks" doesn't. So it *could* have worked it out. But the model learned "brow means thanks", not "no blink means thanks".

## 15 · What I learned  (7:30)
**Show:** a few cards — pick the ones you want to talk about.

> A few things I learned. First, design your data around your question — that's what let me actually *measure* that more signals help. Second, baselines keep you honest — the oracle is how I found out the model was learning timing. Third, checking what already exists early on changed my whole project, from lips to eyes. And the biggest one: measure before you believe.

## 16 · Reflections  (8:05)
**Show:** left column, then right column.

> What surprised me — beating the oracle, the brow shortcut, and honestly my own mistakes. At one point I blamed the vocoder for the error, but I was comparing numbers in different units. Checking properly fixed that.
>
> What I'd do next — the big one is real data, recorded from a webcam, because right now it's all generated. Then more words, clearer speech, and maybe the person's own voice, in real time.

## 17 · Summary + thank you  (8:45)
**Show:** the bullets, then the box at the bottom.

> So to sum up — eye, blink and brow movement can be turned straight into speech, and the blink and brow carry what gaze alone can't. All the code and the notebook are on GitHub, at the link here. Thanks for watching!

## 18 · References  (9:05)
> And these are my references.

---

## If you're running long or short
- **Long:** on slide 4, just say the last two sentences. On slide 15, pick two cards instead of four.
- **Short:** on slide 13, add — "Taking away velocity barely changes the word, but it doubles the error in timing."

## If someone asks…
- **"Why fake data?"** — "I needed pairs where the eye movement is exactly the same, so I could measure what blink and brow add. Real recordings are the next step."
- **"Isn't 100% suspicious?"** — "On clean generated data with eight words, it's expected. The interesting part is where it fails — with noise and missing signals — and it fails exactly where you'd expect."
- **"Did you check if this exists?"** — "Yes. Lips-to-speech exists, which is why I moved to eyes and brows. I found eye gestures used for clicks or typing, but not straight to speech."

## Where the numbers come from
All from the logs in `code/`: 0.47 → 0.91 (`ms1_log.txt`), 0.383 / 0.159 / 0.083 and 1.00 (`ms3_log.txt`), 0.380 → 0.400 (`vocoder_log.txt`), 0.99 with noise and 0.49 / 0.75 / 0.75 (`ms5_log.txt`), and the word swaps (`ablation_confusions_log.txt`).
