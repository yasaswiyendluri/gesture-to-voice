"""Apples-to-apples vocoder error: Griffin-Lim on the TRUE mel vs on the GENERATED mel,
same 20 test samples, same metric, reported on all frames and on speech frames."""
import numpy as np, torch, librosa
from ms3_model import Gesture2Voice, idx, X, M, SPEECH, dev
SR, N_FFT, HOP = 16000, 512, 128
d = np.load("ms2_processed.npz"); mu, sd = float(d["mel_mu"]), float(d["mel_sd"])
m = Gesture2Voice(); m.load_state_dict(torch.load("ms3_model.pt")); m.eval()
den = lambda z: np.exp(np.clip(z * sd + mu, -20, 6))
np.random.seed(0)
def err(mel_lin, true_lin, sp):
    wav = librosa.feature.inverse.mel_to_audio(mel_lin, sr=SR, n_fft=N_FFT, hop_length=HOP, power=1.0, n_iter=60, fmin=0, fmax=8000)
    g = librosa.feature.melspectrogram(y=wav, sr=SR, n_fft=N_FFT, hop_length=HOP, n_mels=80, fmin=0, fmax=8000, power=1.0)
    n = min(g.shape[1], true_lin.shape[1])
    e = np.abs(np.log(np.maximum(g[:, :n], 1e-5)) - np.log(np.maximum(true_lin[:, :n], 1e-5)))
    return e.mean(), e[:, sp[:n]].mean()
rows = {"true mel -> GL": [], "generated mel -> GL": [], "generated mel (no vocoder)": []}
for j in idx[2].numpy()[:20]:
    j = int(j); t = den(M[j].numpy()); sp = SPEECH[j].numpy()
    with torch.no_grad(): p = m(X[j:j+1])[0][0].numpy()
    rows["true mel -> GL"].append(err(t, t, sp))
    rows["generated mel -> GL"].append(err(den(p), t, sp))
    e = np.abs(np.log(np.maximum(den(p), 1e-5)) - np.log(np.maximum(t, 1e-5)))
    rows["generated mel (no vocoder)"].append((e.mean(), e[:, sp].mean()))
print("condition                  | log-mel err all frames | speech frames")
for k, v in rows.items():
    v = np.array(v); print(f"{k:26s} | {v[:,0].mean():.3f}                  | {v[:,1].mean():.3f}")
