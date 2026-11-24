import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import lfilter, find_peaks

SR, FS, T_SIG = 16000, 30, 90                 # audio rate, signal rate (Hz), frames (3 s)
N_AUD = int(SR * 1.28)                        # 20480 samples
CLASSES = ["yes","no","water","help","pain","thanks","tired","more"]
PHONES  = {"yes":"ies","no":"no","water":"uoa","help":"fem",
           "pain":"main","thanks":"sans","tired":"ias","more":"mo"}
U,D,L,R,C = (0,.8),(0,-.8),(-.8,0),(.8,0),(0,0)
# gaze waypoints, intentional blink times, brow-bump times (fractions of gesture)
PROTO = {
 "yes":   ([C,U,C],[.7],[]),        "thanks":([C,U,C],[],[.7]),
 "no":    ([C,L,R],[],[]),          "pain":  ([C,L,R],[.4,.7],[]),
 "water": ([C,D,R],[.3],[]),        "tired": ([C,D,R],[.3,.55],[]),
 "help":  ([U,D,U],[],[.2,.8]),     "more":  ([U,D,U],[.5],[]),
}
TR = [0.3, 0.65]                              # saccade times (fraction of gesture)

# ---------- movement signals: (4, 90) = gaze_x, gaze_y, eyelid closure, brow ----------
def gauss(t, mu, sig, amp): return amp*np.exp(-0.5*((t-mu)/sig)**2)

def make_signal(cls, speed, rng):
    wps, blinks, brows = PROTO[cls]
    t = np.arange(T_SIG)/FS
    start, dur = rng.uniform(0.1, 0.4), 2.0*speed
    sig = lambda z: 1/(1+np.exp(-z))
    gx = np.full(T_SIG, wps[0][0], float); gy = np.full(T_SIG, wps[0][1], float)
    for k, tr in enumerate(TR):               # fast saccades between fixations
        tk = start + dur*tr + rng.normal(0, .03)
        s = sig((t-tk)/0.02)
        gx += (wps[k+1][0]-wps[k][0])*s;  gy += (wps[k+1][1]-wps[k][1])*s
    gain = rng.uniform(0.85, 1.15)            # per-sample amplitude variation
    drift = np.cumsum(rng.normal(0, .004, T_SIG))
    jit = lambda: np.convolve(rng.normal(0, .06, T_SIG), np.ones(4)/4, "same")
    gx = gx*gain + drift + jit() + rng.normal(0, .03, T_SIG)
    gy = gy*gain - drift + jit() + rng.normal(0, .03, T_SIG)
    lid = np.zeros(T_SIG); brow = np.zeros(T_SIG)
    for b in blinks:                          # deliberate blinks
        lid += gauss(t, start+dur*b+rng.normal(0,.05), .06, rng.uniform(.85,1))
    for b in brows:                           # brow micro-motions (weaker, wider)
        brow += gauss(t, start+dur*b+rng.normal(0,.05), .12, rng.uniform(.5,1))
    for _ in range(rng.poisson(0.25*3)):      # spurious natural blinks (distractors)
        lid += gauss(t, rng.uniform(0,3), .04, rng.uniform(.6,.9))
    lid += rng.normal(0,.03,T_SIG); brow += rng.normal(0,.06,T_SIG)
    return np.stack([gx, gy, lid, brow]).astype(np.float32)

# ---------- speech: formant (source-filter) synthesizer ----------
FORM = {"a":(800,1200,2500),"e":(500,1900,2500),"i":(300,2300,3000),
        "o":(500,900,2400), "u":(320,800,2300),
        "m":(250,1000,2200),"n":(250,1400,2300)}      # vowels + nasals
BW = (80, 100, 150)

def resonator(x, f, bw):
    r = np.exp(-np.pi*bw/SR); b = 2*r*np.cos(2*np.pi*f/SR); c = -r*r
    return lfilter([1-b-c], [1, -b, -c], x)

def phoneme(ph, n, f0_track, rng):
    if ph in FORM:                            # voiced: pulse train -> tilt -> 3 formants
        phase = np.cumsum(f0_track/SR)
        x = np.r_[0, np.diff(np.floor(phase))].clip(0, 1)
        x = lfilter([1], [1, -0.95], x)
        for f, bw in zip(FORM[ph], BW): x = resonator(x, f, bw)
        target = 0.06 if ph in "mn" else 0.12
    else:                                     # fricatives: shaped noise
        x = np.diff(rng.normal(0, 1, n+1))
        x = resonator(x, 5500 if ph == "s" else 2500, 1500 if ph == "s" else 2000)
        target = 0.05
    return x * target / (np.sqrt(np.mean(x**2)) + 1e-9)

def make_audio(cls, speed, f0_base, rng):
    ov = int(0.03*SR); hop = int(0.2*speed*SR); seg_n = hop + ov
    out = np.zeros(N_AUD); pos = int(0.05*SR)
    for i, ph in enumerate(PHONES[cls]):
        f0 = f0_base*(1 - 0.1*(pos+i*hop)/N_AUD)*np.ones(seg_n)   # gentle falling pitch
        seg = phoneme(ph, seg_n, f0, rng)
        w = np.ones(seg_n)
        w[:ov] = np.sin(np.linspace(0, np.pi/2, ov))**2
        w[-ov:] = np.cos(np.linspace(0, np.pi/2, ov))**2
        out[pos:pos+seg_n] += seg*w; pos += hop
    return (0.8*out/np.abs(out).max()).astype(np.float32)

# ---------- build dataset ----------
def build(n_per_class=100, seed=0):
    rng = np.random.default_rng(seed)
    S, A, Y, SP = [], [], [], []
    for ci, cls in enumerate(CLASSES):
        for j in range(n_per_class):
            speed = rng.uniform(0.8, 1.25); f0 = 120*(1+0.05*rng.normal())
            S.append(make_signal(cls, speed, rng)); A.append(make_audio(cls, speed, f0, rng))
            Y.append(ci); SP.append(0 if j < 70 else (1 if j < 85 else 2))  # train/val/test
    return np.stack(S), np.stack(A), np.array(Y), np.array(SP)

if __name__ == "__main__":
    S, A, Y, SP = build()
    # ---- self-checks ----
    assert S.shape == (800,4,T_SIG) and A.shape == (800,N_AUD)
    assert np.isfinite(S).all() and np.isfinite(A).all() and np.abs(A).max() <= 0.8+1e-6
    assert (np.bincount(Y) == 100).all() and [(SP==k).sum() for k in range(3)] == [560,120,120]
    print("shapes/finite/balance OK:", S.shape, A.shape)
    np.savez_compressed("gesture2voice_ds.npz", signals=S,
        audio=(A*32767).astype(np.int16), labels=Y, split=SP, classes=CLASSES)

    # ---- sanity: are classes separable from signals? (nearest class-mean, train->test) ----
    def acc(ch):
        X = S[:, ch, :].reshape(len(S), -1); tr, te = SP==0, SP==2
        mu = np.stack([X[tr & (Y==c)].mean(0) for c in range(8)])
        pred = np.argmin(((X[te][:,None]-mu[None])**2).sum(-1), 1)
        return (pred == Y[te]).mean()
    print("nearest-mean acc | gaze only: %.2f | gaze+blink+brow: %.2f" % (acc([0,1]), acc([0,1,2,3])))

    # ---- Figure 1: same gaze path, different meaning ----
    fig, ax = plt.subplots(4, 2, figsize=(10, 9))
    for col, cls in enumerate(["yes", "thanks"]):
        i = np.where(Y == CLASSES.index(cls))[0][0]; t = np.arange(T_SIG)/FS
        ax[0,col].plot(t, S[i,0], label="gaze x"); ax[0,col].plot(t, S[i,1], label="gaze y")
        ax[0,col].set_title(f'"{cls}"  (gaze path C-U-C)'); ax[0,col].legend(fontsize=7)
        ax[1,col].plot(t, S[i,2], "r", label="eyelid closure"); ax[1,col].plot(t, S[i,3], "g", label="brow")
        ax[1,col].legend(fontsize=7)
        ax[2,col].plot(np.arange(N_AUD)/SR, A[i], lw=.4); ax[2,col].set_ylabel("waveform")
        ax[3,col].specgram(A[i], NFFT=512, Fs=SR, noverlap=384, cmap="magma")
        ax[3,col].set_facecolor("black")           # digital silence (log 0) -> black, not white
        ax[3,col].set_ylim(0, 6000); ax[3,col].set_xlabel("time (s)"); ax[3,col].set_ylabel("Hz")
        ax[0,col].set_ylabel("gaze (norm. units)"); ax[1,col].set_ylabel("blink / brow")
        ax[0,col].set_xlabel("time (s)"); ax[1,col].set_xlabel("time (s)"); ax[2,col].set_xlabel("time (s)")
    plt.suptitle("Fig. 1 - Same gaze path (Centre-Up-Centre), different word: blink vs. brow raise disambiguates\n"
                 "(movement signals, 3 s @ 30 Hz; target speech, 1.28 s @ 16 kHz; small extra blinks are spurious natural blinks)",
                 fontsize=10)
    plt.tight_layout(); plt.savefig("fig1_same_gaze_diff_voice.png", dpi=130); plt.close()

    # ---- Figure 2: one spectrogram per word ----
    fig, ax = plt.subplots(2, 4, figsize=(12, 5))
    for c, a in enumerate(ax.ravel()):
        i = np.where(Y == c)[0][0]
        a.specgram(A[i], NFFT=512, Fs=SR, noverlap=384, cmap="magma"); a.set_ylim(0, 6000)
        a.set_facecolor("black"); a.set_title(f'"{CLASSES[c]}"  (phones: {PHONES[CLASSES[c]]})', fontsize=9)
        if c % 4 == 0: a.set_ylabel("frequency (Hz)")
        if c >= 4: a.set_xlabel("time (s)")
    plt.suptitle("Fig. 2 - Formant-synthesized target speech for the 8-word vocabulary", fontsize=11)
    plt.tight_layout(); plt.savefig("fig2_all_words.png", dpi=130); plt.close()
