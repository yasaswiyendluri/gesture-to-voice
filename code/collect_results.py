"""Parse ms1..ms5 logs into results.json (consumed by build_presentation.py)
and deliverables/results.md. Interpretive bullet text lives in interpretation.json,
written by hand AFTER reading these numbers."""
import json, re, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
L = {k: open(os.path.join(HERE, f"ms{k}_log.txt"), encoding="utf-8").read() for k in range(1, 6)}
num = lambda pat, txt: [float(x) for x in re.search(pat, txt).groups()]
R = {}
R["nm_gaze"], R["nm_all"] = num(r"gaze only: ([\d.]+) \| gaze\+blink\+brow: ([\d.]+)", L[1])
R["nm_raw4"], R["nm_filt4"], R["nm_vel6"] = num(r"raw 4ch: ([\d.]+) \| filtered 4ch: ([\d.]+) \| filtered\+velocity 6ch: ([\d.]+)", L[2])
R["gl_roundtrip"], = num(r"speech frames: ([\d.]+) \(log units\)", L[2])
R["b_glob"], R["b_cls"] = num(r"global-mean mel: ([\d.]+) \| oracle class-mean mel: ([\d.]+)", L[3])
R["params"] = re.search(r"params: ([\d.]+M)", L[3]).group(1)
R["val_l1"], R["val_l1s"], R["val_acc"] = num(r"val \| L1 all ([\d.]+) \| L1 speech frames ([\d.]+) \| word acc ([\d.]+)", L[3])
R["test_l1"], R["test_l1s"], R["test_acc"] = num(r"test \| L1 all ([\d.]+) \| L1 speech frames ([\d.]+) \| word acc ([\d.]+)", L[3])
R["voc_err"], = num(r"true-vs-resynthesized: ([\d.]+)", L[4])
R["oracle_all"], R["oracle_l1s"] = num(r"oracle class-mean baseline \| L1 all ([\d.]+) \| L1 speech ([\d.]+)", L[5])
nz = re.findall(r"noise std\s+([\d.]+) \| L1 speech ([\d.]+) \| word acc ([\d.]+)", L[5])
R["noise"] = [float(a) for a, _, _ in nz]; R["noise_l1s"] = [float(b) for _, b, _ in nz]; R["noise_acc"] = [float(c) for _, _, c in nz]
R["ablation"] = {m[0].strip(): {"l1": float(m[1]), "l1s": float(m[2]), "acc": float(m[3])}
                 for m in re.findall(r"^(.{22}) \| L1 all ([\d.]+) \| L1 speech ([\d.]+) \| word acc ([\d.]+)", L[5], re.M)}
R["consistency_ok"] = "consistency check passed" in L[5]
V = open(os.path.join(HERE, "vocoder_log.txt"), encoding="utf-8").read()
R["voc_true_all"], R["voc_true_sp"] = num(r"true mel -> GL\s+\| ([\d.]+)\s+\| ([\d.]+)", V)
R["voc_gen_all"], R["voc_gen_sp"] = num(r"generated mel -> GL\s+\| ([\d.]+)\s+\| ([\d.]+)", V)
R["voc_novoc_all"], R["voc_novoc_sp"] = num(r"generated mel \(no vocoder\)\s+\| ([\d.]+)\s+\| ([\d.]+)", V)
R.update(json.load(open(os.path.join(HERE, "interpretation.json"), encoding="utf-8")))
json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1)

md = f"""# Results — Gesture-to-Voice (DA3021, Yendluri Yasaswi, 240150040)

All numbers below are parsed directly from the run logs in `code/ms*_log.txt`
(local CPU re-run of the full pipeline, seed 0). Figures are in `deliverables/figures/`.

## Milestone 1 — synthetic multimodal dataset (Fig. 1, Fig. 2)
800 samples = 8 words x 100; split 560 / 120 / 120. Movement 4 ch @ 30 Hz x 3 s; speech 16 kHz x 1.28 s.

| Nearest class-mean classifier (test) | Accuracy |
|---|---|
| gaze only | {R['nm_gaze']:.2f} |
| gaze + blink + brow | {R['nm_all']:.2f} |

## Milestone 2 — preprocessing (Fig. 3)
| Input representation | Nearest-mean acc |
|---|---|
| raw 4 ch | {R['nm_raw4']:.2f} |
| low-pass filtered 4 ch | {R['nm_filt4']:.2f} |
| filtered + gaze velocity, 6 ch | {R['nm_vel6']:.2f} |

Griffin-Lim round trip of the true mel (speech frames): **{R['gl_roundtrip']:.3f}** log units.

## Milestone 3 — Gesture2Voice model (Fig. 4, Fig. 5)
{R['params']} parameters; 60 epochs; best-validation checkpoint.

| Test set (120) | L1 all frames | L1 speech frames | Word acc |
|---|---|---|---|
| Global-mean mel baseline | {R['b_glob']:.3f} | – | – |
| Oracle class-mean mel baseline | {R['b_cls']:.3f} | {R['oracle_l1s']:.3f} | (given) |
| **Gesture2Voice** | **{R['test_l1']:.3f}** | **{R['test_l1s']:.3f}** | **{R['test_acc']:.2f}** |

Validation: L1 {R['val_l1']:.3f}, speech-frame L1 {R['val_l1s']:.3f}, word acc {R['val_acc']:.2f}.

## Milestone 4 — Griffin-Lim vocoder (Fig. 6)
Waveforms finite and bounded. Mean |log-mel error| of re-encoded generated audio vs. true mel
(20 test samples): **{R['voc_err']:.3f}** log units. Audio: `gen_yes_from_gesture.wav`, `resynth_yes_from_true_mel.wav`.

**Where does that error come from?** (`vocoder_breakdown.py`, same 20 test samples, same metric, un-normalized log units)

| Condition | All frames | Speech frames |
|---|---|---|
| True mel -> Griffin-Lim | {R['voc_true_all']:.3f} | {R['voc_true_sp']:.3f} |
| Generated mel, no vocoder | {R['voc_novoc_all']:.3f} | {R['voc_novoc_sp']:.3f} |
| Generated mel -> Griffin-Lim | {R['voc_gen_all']:.3f} | {R['voc_gen_sp']:.3f} |

Griffin-Lim adds only ~{R['voc_gen_all'] - R['voc_novoc_all']:.2f} log units; the ~0.40 is almost entirely the
model's own mel error expressed in raw log units (the model's z-scored L1 x mel std {3.65:.2f} ~ 0.30 over the
full test set; this 20-sample subset is "yes"/"no" only, because test indices are class-sorted). This corrects
the Milestone 4 note in the original README, which read 0.399 as vocoder error "on top of" the model's 0.130 -
those two numbers are in different units. (Griffin-Lim starts from a random phase, so these values vary by ~0.005 run to run.)

## Milestone 5 — robustness and modality ablation (Fig. 7)
Consistency check (noise 0 == full-modality evaluation): **{'passed' if R['consistency_ok'] else 'FAILED'}**.

| Gaussian noise std (z-units) | L1 speech | Word acc |
|---|---|---|
""" + "\n".join(f"| {s:.2f} | {l:.3f} | {a:.2f} |" for s, l, a in zip(R["noise"], R["noise_l1s"], R["noise_acc"])) + f"""

Speech-frame oracle class-mean baseline (reference line in Fig. 7): {R['oracle_l1s']:.3f}.

| Inputs kept at inference (others zeroed = train mean) | L1 all | L1 speech | Word acc |
|---|---|---|---|
""" + "\n".join(f"| {n} | {v['l1']:.3f} | {v['l1s']:.3f} | {v['acc']:.2f} |" for n, v in R["ablation"].items()) + """

Confusions under each ablation (`ablation_confusions.py`, test set of 120 = 15 per word):

```
""" + open(os.path.join(HERE, "ablation_confusions_log.txt"), encoding="utf-8").read().strip() + """
```

### Interpretation
""" +"\n".join(f"- {html.unescape(re.sub("<[^>]+>", "", b))}" for b in R["noise_bullets"] + R["ablation_bullets"]) + """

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
"""
open(os.path.join(HERE, "..", "deliverables", "results.md"), "w", encoding="utf-8").write(md)
print(json.dumps({k: v for k, v in R.items() if not k.endswith("bullets")}, indent=1))
