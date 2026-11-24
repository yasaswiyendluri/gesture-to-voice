import numpy as np, librosa, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import butter, sosfiltfilt

SR, FS = 16000, 30
N_FFT, HOP, N_MELS = 512, 128, 80
CUTOFF = 8.0                                   # Hz, low-pass for movement signals

d = np.load("gesture2voice_ds.npz", allow_pickle=True)
S_raw, Y, SP = d["signals"], d["labels"], d["split"]
A = d["audio"].astype(np.float32) / 32767.0
CLASSES = list(d["classes"]); tr = SP == 0

# ---------- 1) movement signals: low-pass -> add gaze velocity -> z-score (train stats) ----------
sos = butter(3, CUTOFF, btype="low", fs=FS, output="sos")
S_f = sosfiltfilt(sos, S_raw, axis=-1).astype(np.float32)           # zero-phase, no time shift
vel = np.gradient(S_f[:, :2, :], axis=-1) * FS                      # gaze velocity (units/s)
X = np.concatenate([S_f, vel], axis=1).astype(np.float32)           # (N, 6, 90)
sig_mu = X[tr].mean(axis=(0, 2), keepdims=True)                     # per-channel, train only
sig_sd = X[tr].std(axis=(0, 2), keepdims=True) + 1e-8
X = ((X - sig_mu) / sig_sd).astype(np.float32)

# ---------- 2) speech targets: 80-bin log-mel (magnitude), global z-score (train stats) ----------
def logmel(y):
    m = librosa.feature.melspectrogram(y=y, sr=SR, n_fft=N_FFT, hop_length=HOP,
                                       n_mels=N_MELS, fmin=0, fmax=8000, power=1.0)
    return np.log(np.maximum(m, 1e-5))
M_raw = np.stack([logmel(a) for a in A]).astype(np.float32)         # (N, 80, 161)
mel_mu, mel_sd = M_raw[tr].mean(), M_raw[tr].std()
M = ((M_raw - mel_mu) / mel_sd).astype(np.float32)

# ---------- checks ----------
N = len(Y)
assert X.shape == (N, 6, 90) and M.shape == (N, N_MELS, 161)
assert np.isfinite(X).all() and np.isfinite(M).all()
assert np.allclose(X[tr].mean(axis=(0, 2)), 0, atol=1e-4) and np.allclose(X[tr].std(axis=(0, 2)), 1, atol=1e-3)
assert abs(M[tr].mean()) < 1e-3 and abs(M[tr].std() - 1) < 1e-3
print("shapes/finite/normalisation OK:", X.shape, M.shape)

def nm_acc(Z):                                  # nearest class-mean on flattened signals
    Zf = Z.reshape(N, -1); te = SP == 2
    mu = np.stack([Zf[tr & (Y == c)].mean(0) for c in range(8)])
    return (np.argmin(((Zf[te][:, None] - mu[None]) ** 2).sum(-1), 1) == Y[te]).mean()
z = lambda Z: (Z - Z[tr].mean(axis=(0, 2), keepdims=True)) / (Z[tr].std(axis=(0, 2), keepdims=True) + 1e-8)
print("nearest-mean acc | raw 4ch: %.2f | filtered 4ch: %.2f | filtered+velocity 6ch: %.2f"
      % (nm_acc(z(S_raw)), nm_acc(z(S_f)), nm_acc(X)))

# mel invertibility preview: Griffin-Lim from true mel, compare re-computed log-mel
i0 = int(np.where(Y == CLASSES.index("yes"))[0][0])
rec = librosa.feature.inverse.mel_to_audio(np.exp(M_raw[i0]), sr=SR, n_fft=N_FFT, hop_length=HOP,
                                           power=1.0, n_iter=32, fmin=0, fmax=8000)
rec = np.pad(rec, (0, max(0, A.shape[1] - len(rec))))[:A.shape[1]]
sp = slice(int(0.05*SR/HOP), int(0.75*SR/HOP))  # speech frames of this sample
err = np.abs(logmel(rec)[:, sp] - M_raw[i0][:, sp]).mean()
print("Griffin-Lim round-trip mean |log-mel error| on speech frames: %.3f (log units)" % err)

np.savez_compressed("ms2_processed.npz", X=X, M=M, labels=Y, split=SP, classes=CLASSES,
                    sig_mu=sig_mu, sig_sd=sig_sd, mel_mu=mel_mu, mel_sd=mel_sd)

# ---------- figure ----------
t = np.arange(90) / FS
fig, ax = plt.subplots(4, 1, figsize=(8, 9))
ax[0].plot(t, S_raw[i0, 1], alpha=.45, label="raw"); ax[0].plot(t, S_f[i0, 1], "k", label="filtered")
ax[0].set_ylabel("gaze y"); ax[0].legend(fontsize=7)
ax[1].plot(t, S_raw[i0, 2], "r", alpha=.45, label="raw"); ax[1].plot(t, S_f[i0, 2], "k", label="filtered")
ax[1].set_ylabel("eyelid closure"); ax[1].legend(fontsize=7)
ax[2].plot(t, vel[i0, 1], "g"); ax[2].set_ylabel("gaze-y velocity"); ax[2].set_xlabel("time (s)")
im = ax[3].imshow(M[i0], origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, N_MELS])
ax[3].set_ylabel("mel bin"); ax[3].set_xlabel("time (s)"); ax[3].set_title("target log-mel (z-scored)")
plt.colorbar(im, ax=ax[3], pad=0.01)
ax[0].set_xlabel("time (s)"); ax[1].set_xlabel("time (s)")
plt.suptitle('Fig. 3 - Preprocessing of one "yes" sample: 8 Hz low-pass, gaze velocity, log-mel target', fontsize=10)
plt.tight_layout()
plt.savefig("fig3_preprocessing.png", dpi=130)
