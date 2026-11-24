import numpy as np, torch, soundfile as sf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import librosa
from ms3_model import Gesture2Voice, idx, X, M, Y, CLASSES, dev

SR, N_FFT, HOP = 16000, 512, 128
d = np.load("ms2_processed.npz", allow_pickle=True)
mel_mu, mel_sd = float(d["mel_mu"]), float(d["mel_sd"])

model = Gesture2Voice().to(dev)
model.load_state_dict(torch.load("ms3_model.pt", map_location=dev))
model.eval()

def denorm_mel(m_z):                       # undo z-score, undo log -> linear magnitude mel
    return np.exp(np.clip(m_z * mel_sd + mel_mu, -20, 6))

def synthesize(j):
    with torch.no_grad():
        pm, _ = model(X[j:j+1].to(dev))
    mel_lin = denorm_mel(pm[0].cpu().numpy())
    wav = librosa.feature.inverse.mel_to_audio(
        mel_lin, sr=SR, n_fft=N_FFT, hop_length=HOP, power=1.0,
        n_iter=60, fmin=0, fmax=8000)
    return wav, mel_lin

# ---------- checks ----------
test_ids = idx[2].numpy()
assert len(test_ids) > 0
errs = []
for j in test_ids[:20]:
    wav, _ = synthesize(int(j))
    assert np.isfinite(wav).all(), f"non-finite waveform at {j}"
    assert np.abs(wav).max() < 50, f"exploded waveform at {j}"       # sanity bound
    # re-encode generated audio and compare to the TRUE target mel (not self-consistency)
    true_mel = denorm_mel(M[j].numpy())
    gen_mel = np.abs(librosa.feature.melspectrogram(
        y=wav.astype(np.float32), sr=SR, n_fft=N_FFT, hop_length=HOP,
        n_mels=80, fmin=0, fmax=8000, power=1.0))
    n = min(true_mel.shape[1], gen_mel.shape[1])
    errs.append(np.abs(np.log(np.maximum(gen_mel[:, :n], 1e-5)) -
                        np.log(np.maximum(true_mel[:, :n], 1e-5))).mean())
print("waveforms finite/bounded: OK | mean |log-mel error| true-vs-resynthesized: %.3f" % np.mean(errs))

# ---------- save example audio ----------
j_yes = int(idx[2][np.where(Y[idx[2]].numpy() == CLASSES.index("yes"))[0][0]])
wav_pred, mel_pred = synthesize(j_yes)
wav_true = librosa.feature.inverse.mel_to_audio(
    denorm_mel(M[j_yes].numpy()), sr=SR, n_fft=N_FFT, hop_length=HOP,
    power=1.0, n_iter=60, fmin=0, fmax=8000)
sf.write("gen_yes_from_gesture.wav", wav_pred, SR)
sf.write("resynth_yes_from_true_mel.wav", wav_true, SR)

# ---------- figure: waveform + spectrogram, true vs generated ----------
fig, ax = plt.subplots(2, 2, figsize=(10, 6))
ax[0,0].plot(wav_true, lw=.4); ax[0,0].set_title("true mel -> Griffin-Lim"); ax[0,0].set_ylabel("waveform")
ax[0,1].plot(wav_pred, lw=.4); ax[0,1].set_title("gesture -> model -> Griffin-Lim")
ax[1,0].specgram(wav_true, NFFT=N_FFT, Fs=SR, noverlap=N_FFT-HOP, cmap="magma"); ax[1,0].set_ylim(0,6000)
ax[1,1].specgram(wav_pred, NFFT=N_FFT, Fs=SR, noverlap=N_FFT-HOP, cmap="magma"); ax[1,1].set_ylim(0,6000)
ax[1,0].set_xlabel("time (s)"); ax[1,1].set_xlabel("time (s)")
ax[1,0].set_ylabel("frequency (Hz)")
for a in ax[1]: a.set_facecolor("black")                  # digital silence -> black
for a in ax[0]: a.set_xlabel("sample (16 kHz)")
plt.suptitle('Fig. 6 - Held-out test example "yes": vocoded from the true mel (left) vs. generated from eye/face movement (right)',
             fontsize=10); plt.tight_layout()
plt.savefig("fig6_waveform_compare.png", dpi=130)
