# Results — Gesture-to-Voice (DA3021, Yendluri Yasaswi, 240150040)

All numbers below are parsed directly from the run logs in `code/ms*_log.txt`
(local CPU re-run of the full pipeline, seed 0). Figures are in `deliverables/figures/`.

## Milestone 1 — synthetic multimodal dataset (Fig. 1, Fig. 2)
800 samples = 8 words x 100; split 560 / 120 / 120. Movement 4 ch @ 30 Hz x 3 s; speech 16 kHz x 1.28 s.

| Nearest class-mean classifier (test) | Accuracy |
|---|---|
| gaze only | 0.47 |
| gaze + blink + brow | 0.91 |

## Milestone 2 — preprocessing (Fig. 3)
| Input representation | Nearest-mean acc |
|---|---|
| raw 4 ch | 0.94 |
| low-pass filtered 4 ch | 0.94 |
| filtered + gaze velocity, 6 ch | 0.95 |

Griffin-Lim round trip of the true mel (speech frames): **0.086** log units.

## Milestone 3 — Gesture2Voice model (Fig. 4, Fig. 5)
0.54M parameters; 60 epochs; best-validation checkpoint.

| Test set (120) | L1 all frames | L1 speech frames | Word acc |
|---|---|---|---|
| Global-mean mel baseline | 0.383 | – | – |
| Oracle class-mean mel baseline | 0.159 | 0.230 | (given) |
| **Gesture2Voice** | **0.083** | **0.130** | **1.00** |

Validation: L1 0.078, speech-frame L1 0.130, word acc 1.00.

## Milestone 4 — Griffin-Lim vocoder (Fig. 6)
Waveforms finite and bounded. Mean |log-mel error| of re-encoded generated audio vs. true mel
(20 test samples): **0.400** log units. Audio: `gen_yes_from_gesture.wav`, `resynth_yes_from_true_mel.wav`.

**Where does that error come from?** (`vocoder_breakdown.py`, same 20 test samples, same metric, un-normalized log units)

| Condition | All frames | Speech frames |
|---|---|---|
| True mel -> Griffin-Lim | 0.069 | 0.083 |
| Generated mel, no vocoder | 0.380 | 0.572 |
| Generated mel -> Griffin-Lim | 0.400 | 0.567 |

Griffin-Lim adds only ~0.02 log units; the ~0.40 is almost entirely the
model's own mel error expressed in raw log units (the model's z-scored L1 x mel std 3.65 ~ 0.30 over the
full test set; this 20-sample subset is "yes"/"no" only, because test indices are class-sorted). This corrects
the Milestone 4 note in the original README, which read 0.399 as vocoder error "on top of" the model's 0.130 -
those two numbers are in different units. (Griffin-Lim starts from a random phase, so these values vary by ~0.005 run to run.)

## Milestone 5 — robustness and modality ablation (Fig. 7)
Consistency check (noise 0 == full-modality evaluation): **passed**.

| Gaussian noise std (z-units) | L1 speech | Word acc |
|---|---|---|
| 0.00 | 0.130 | 1.00 |
| 0.25 | 0.138 | 0.99 |
| 0.50 | 0.151 | 1.00 |
| 0.75 | 0.180 | 1.00 |
| 1.00 | 0.226 | 0.99 |
| 1.50 | 0.343 | 0.77 |
| 2.00 | 0.408 | 0.45 |
| 3.00 | 0.497 | 0.23 |

Speech-frame oracle class-mean baseline (reference line in Fig. 7): 0.230.

| Inputs kept at inference (others zeroed = train mean) | L1 all | L1 speech | Word acc |
|---|---|---|---|
| gaze only | 0.334 | 0.482 | 0.49 |
| gaze+blink+brow | 0.241 | 0.269 | 0.97 |
| full (6ch, trained) | 0.083 | 0.130 | 1.00 |
| full minus eyelid | 0.182 | 0.310 | 0.75 |
| full minus brow | 0.203 | 0.328 | 0.75 |

Confusions under each ablation (`ablation_confusions.py`, test set of 120 = 15 per word):

```
all modalities  | errors   0 | 
gaze only       | errors  61 | help->more x15, pain->no x15, thanks->yes x15, tired->water x15, no->water x1
minus eyelid    | errors  30 | pain->no x15, tired->water x15
minus brow      | errors  30 | help->more x15, thanks->yes x15
minus velocity  | errors   3 | water->tired x2, no->pain x1
```

### Interpretation
- Word identity is robust: accuracy stays at 0.99-1.00 up to noise std 1.0 - noise as large as each channel's own spread.
- Speech quality degrades gracefully and monotonically: speech-frame L1 0.130 → 0.226 at std 1.0, which is still just below the oracle class-mean (0.230).
- Beyond std 1.5 the input is mostly noise: accuracy falls to 0.77, 0.45 and 0.23 (chance = 0.125). Training used only std 0.05 noise.
- Gaze only → 0.49 word accuracy, almost exactly the 0.5 ceiling: 60 of its 61 errors fall inside the four gaze-sharing pairs (yes/thanks, no/pain, water/tired, help/more).
- Removing the eyelid → 0.75: pain is heard as "no" and tired as "water" (the words defined by extra blinks).
- Removing the brow → 0.75: thanks becomes "yes" and help becomes "more". Blinks alone could in principle still separate these, so the model treats a brow raise as positive evidence; it did not learn "no blink means thanks".
- Removing velocity barely changes accuracy (0.97) but doubles speech-frame L1 (0.130 → 0.269): velocity carries timing, not word identity.
- Caveat: channels are zeroed at test time without retraining, so this measures what the trained model relies on.

## Figure index
| File | Shows |
|---|---|
| fig1_same_gaze_diff_voice.png | "yes" vs "thanks": identical gaze path, different blink/brow and different speech |
| fig2_all_words.png | Spectrogram of each of the 8 target words |
| fig3_preprocessing.png | Raw vs filtered gaze/eyelid, gaze velocity, z-scored target log-mel |
| fig4_training.png | Train/val L1 with baselines; validation word accuracy |
| fig5_pred_vs_target.png | Test "thanks": target vs generated mel |
| fig6_waveform_compare.png | Test "yes": waveform + spectrogram, true-mel Griffin-Lim vs model |
| fig7_robustness_ablation.png | Noise robustness curve; modality ablation bars |
| fig8_ablation_confusions.png | Confusion matrices with modalities removed (gaze-sharing pairs boxed) |
| slide_figures/s_*.png | Slide-sized versions used in the presentation (same data, larger type, single-axis charts) plus explanatory diagrams |
