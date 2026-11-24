# Gesture-to-Voice

**Turning eye, blink and brow movements directly into speech — no keyboard, no text in between.**

Course project for **DA3021 Multi-modal Data Processing and Learning**, IIT Guwahati (Monsoon 2026)
Instructor: Prof. Neeraj Kumar Sharma
Student: **Yendluri Yasaswi** (240150040)

---

## The idea

People with ALS or locked-in syndrome often lose speech and hand control but keep control of their eyes, eyelids and brows. Today's eye-gaze communication aids make them **spell words letter by letter**, then a text-to-speech engine reads the text — only a few words per minute.

This project asks: *can a model map the movement signal itself straight to speech audio?*

```
gaze + blink + brow  ──►  Gesture2Voice model  ──►  mel spectrogram  ──►  audio
   (movement, 30 Hz)       (Conv1D + BiGRU encoder,        (80 bands)       (Griffin-Lim)
                            cross-attention decoder)
```

## Data

No public dataset pairs eye/brow gestures with intended words, so the data is **computer-generated**:
8 words (*yes, no, water, help, pain, thanks, tired, more*) × 100 variations = **800 examples**,
split 560 / 120 / 120 (train / validation / test). Words come in **pairs with identical gaze paths**
(e.g. *yes* / *thanks*), so only a blink or a brow raise tells them apart.

## Key results (120 unseen test examples)

| Result | Value |
|---|---|
| Nearest-mean accuracy: gaze only → gaze + blink + brow | 0.47 → 0.91 |
| Spectrogram error (L1): average baseline / oracle that knows the word / **model** | 0.383 / 0.159 / **0.083** |
| Word accuracy from movement alone | 1.00 |
| Error added by the Griffin-Lim vocoder | ~0.02 (not the bottleneck) |
| Word accuracy with noise as large as the signal itself | 0.99 |
| Word accuracy: gaze only / without eyelid / without brow | 0.49 / 0.75 / 0.75 |

Full tables and interpretation: [`deliverables/results.md`](deliverables/results.md).

## Repository contents

```
deliverables/
  Gesture2Voice_Presentation.pdf    presentation slides
  Video_Script_and_Storyboard.md    script for the 10-minute video
  results.md                        all results, tables and figure index
  references.md                     references
  figures/                          report figures (fig1–fig8) and slide-sized versions
  audio/                            example output: "yes" generated from movement vs. from the true spectrogram
code/
  ms1_dataset.py         build the synthetic movement + speech dataset
  ms2_preprocess.py      filtering, velocity features, log-mel targets
  ms3_model.py           Gesture2Voice model + training
  ms4_vocoder.py         spectrogram → audio (Griffin-Lim)
  ms5_robustness.py      noise robustness and modality ablation
  vocoder_breakdown.py   error before vs. after the vocoder
  ablation_confusions.py which words get confused when a signal is removed
  ms3_model.pt           trained model weights
  *_log.txt              logs of the runs behind every reported number
Gesture2Voice.ipynb      the whole project in one notebook (milestones 1–5 + analyses), with outputs
```

## How to run

Easiest: open **`Gesture2Voice.ipynb`** and run all cells (about 25 minutes on a CPU, mostly training).
Or run the scripts one by one:

```bash
pip install numpy scipy matplotlib librosa torch soundfile
cd code
python ms1_dataset.py      > ms1_log.txt   # dataset + fig1, fig2
python ms2_preprocess.py   > ms2_log.txt   # preprocessing + fig3
python ms3_model.py        > ms3_log.txt   # training (~20 min on CPU) + fig4, fig5
python ms4_vocoder.py      > ms4_log.txt   # audio + fig6
python ms5_robustness.py   > ms5_log.txt   # robustness + fig7
python vocoder_breakdown.py   > vocoder_log.txt
python ablation_confusions.py > ablation_confusions_log.txt   # fig8
python collect_results.py                  # results.json + deliverables/results.md
```

Each script reads the output of the previous one. The data files (`*.npz`) are not stored in the
repository; the first two scripts recreate them. Everything is seeded, so re-running reproduces the
reported numbers (Griffin-Lim values vary by about ±0.005 because it starts from a random phase).

The slides are built with `make_slide_figures_a.py`, `make_slide_figures_b.py` and
`build_presentation.py` (needs `reportlab`; uses the Windows Segoe UI font).

## Limitations

- The data is synthetic; the next step is real webcam recordings of eye, blink and brow movement.
- The vocabulary is a fixed set of 8 words.
- No user study has been done yet.

## References

See [`deliverables/references.md`](deliverables/references.md).
