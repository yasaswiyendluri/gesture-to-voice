# DA3021 Project — Gesture-to-Voice

Translating physical movement signals (gaze, blinks, brow micro-motion) from people
who cannot speak directly into synthesized speech, bypassing text entirely.

## How to run

In order, in the same folder (Colab or local with GPU/CPU):

```bash
pip install numpy scipy matplotlib librosa torch soundfile

python ms1_dataset.py       # builds gesture2voice_ds.npz, fig1, fig2
python ms2_preprocess.py    # builds ms2_processed.npz, fig3
python ms3_model.py         # trains model, saves ms3_model.pt, fig4, fig5
python ms4_vocoder.py       # generates audio, fig6, two .wav files
python ms5_robustness.py    # noise/ablation tests, fig7

# deliverables (after the five milestones; each ms*.py output was saved as ms*_log.txt)
python make_diagrams.py        # presentation diagrams (architecture, AAC comparison, timeline)
python collect_results.py      # (run after the two lines below) parses ms*_log.txt -> results.json + ../deliverables/results.md
python vocoder_breakdown.py > vocoder_log.txt                 # error before vs after Griffin-Lim
python ablation_confusions.py > ablation_confusions_log.txt   # which words swap per ablation
python build_presentation.py   # -> ../deliverables/Gesture2Voice_Presentation.pdf
```

Logs: run each milestone as `python msN_xxx.py > msN_log.txt`; `collect_results.py` reads
those logs so every number in the slides comes from an actual run.

Each script reads the `.npz` output of the previous one. `ms4_vocoder.py` and
`ms5_robustness.py` both import from `ms3_model.py` (model class + loaded tensors),
so don't rename that file.

## Verified results so far (run in Colab, confirmed working)

**Milestone 1 — synthetic dataset**
- 8 words x 100 samples, gaze/blink/brow signals (30 Hz) paired with formant-synthesized
  speech (16 kHz)
- nearest-mean accuracy: gaze only 0.47, gaze+blink+brow 0.91
  -> shows gaze alone can't disambiguate words that share a gaze path; blink/brow do.

**Milestone 2 — preprocessing**
- low-pass filter + gaze velocity channels + z-scoring (train-stats only, no leakage)
- 80-bin log-mel speech targets
- nearest-mean accuracy: raw 4ch 0.94, filtered 4ch 0.94, filtered+velocity 6ch 0.95
- Griffin-Lim mel round-trip error: 0.085 (log units) -> mel targets are invertible

**Milestone 3 — model**
- Gesture2Voice: Conv1D + BiGRU encoder -> Transformer-decoder cross-attention ->
  mel decoder, plus an auxiliary word-classification head
- test L1 (z-scored log-mel): 0.083 overall, 0.130 on speech frames
- baselines: global-mean mel 0.383, oracle class-mean mel 0.159 (model beats both)
- word accuracy: 0.99

**Milestone 4 — vocoder (Griffin-Lim)**
- waveforms finite/bounded: OK
- mean |log-mel error| true-vs-resynthesized: 0.399 (local re-run: 0.401)
- CORRECTION (vocoder_breakdown.py): this is NOT vocoder error on top of 0.130 - the
  two numbers are in different units (raw log vs z-scored). On the same 20 test samples
  the generated mel is 0.380 log units off before Griffin-Lim and 0.400 after, so
  Griffin-Lim adds only ~0.02; true mel -> Griffin-Lim gives 0.068.

**Milestone 5 — robustness + ablation** (local CPU re-run, 23 Nov 2026)
- consistency check passed (noise 0 == full-modality evaluation)
- noise std 0 / 0.5 / 1 / 1.5 / 2 / 3 -> speech L1 0.130 / 0.151 / 0.226 / 0.343 / 0.408 / 0.497,
  word acc 1.00 / 1.00 / 0.99 / 0.77 / 0.45 / 0.23
- ablation (channels zeroed at inference): gaze only 0.49 acc (L1s 0.482), gaze+blink+brow
  0.97 (0.269), full 1.00 (0.130), minus eyelid 0.75 (0.310), minus brow 0.75 (0.328)
- fig7 reference line fixed: speech-frame oracle 0.230 (was the all-frame 0.159)
- ablation_confusions.py: every error falls inside the gaze-sharing word pairs

Local re-run of Milestones 1-4 reproduced the Colab numbers (test L1 0.083; word acc
1.00 vs 0.99; Griffin-Lim round trip 0.086-0.090 - it varies because GL starts from a random phase).

## Remaining milestones

6. Presentation content (Title/Motivation/Historical & Current Perspective/Key
   Highlights/What I Learned/Reflections/References) + 10-min video script.

## Deliverables (due Nov 25, 2026)

1. Working proof-of-concept with experimental figures/plots
2. Visual-heavy presentation PDF
3. 10-minute video walkthrough
