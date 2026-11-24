import time, numpy as np, torch, torch.nn as nn, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

torch.manual_seed(0); np.random.seed(0)
dev = "cuda" if torch.cuda.is_available() else "cpu"
d = np.load("ms2_processed.npz", allow_pickle=True)
X = torch.tensor(d["X"]); M = torch.tensor(d["M"]); Y = torch.tensor(d["labels"]).long()
SP = d["split"]; CLASSES = list(d["classes"])
idx = {k: torch.tensor(np.where(SP == k)[0]) for k in range(3)}        # 0 train, 1 val, 2 test
SIL = M.min().item()                                                   # value of digital silence
SPEECH = (M.mean(1) > SIL + 0.05)                                      # (N, 161) speech-frame mask

class Gesture2Voice(nn.Module):
    def __init__(s, c_in=6, h=64, n_mels=80, t_out=161, n_cls=8, p=0.1):
        super().__init__()
        D = 2 * h
        s.conv = nn.Sequential(nn.Conv1d(c_in, 64, 5, padding=2), nn.GELU(),
                               nn.Conv1d(64, 64, 5, padding=2), nn.GELU())
        s.gru = nn.GRU(64, h, batch_first=True, bidirectional=True)    # movement encoder
        s.pos = nn.Parameter(torch.randn(1, t_out, D) * 0.02)          # learned output-time queries
        s.glob = nn.Linear(2 * D, D)                                   # global context -> queries
        s.dec = nn.TransformerDecoder(nn.TransformerDecoderLayer(
            D, 4, 256, p, batch_first=True, norm_first=True), num_layers=2)
        s.mel = nn.Linear(D, n_mels)                                   # main head: mel frames
        s.cls = nn.Linear(2 * D, n_cls)                                # auxiliary head: word id
    def forward(s, x):                                                 # x: (B, 6, 90)
        h, _ = s.gru(s.conv(x).transpose(1, 2))                        # (B, 90, 128)
        g = torch.cat([h.mean(1), h.max(1).values], -1)                # (B, 256)
        q = s.pos + s.glob(g)[:, None]                                 # (B, 161, 128)
        return s.mel(s.dec(q, h)).transpose(1, 2), s.cls(g)            # (B,80,161), (B,8)

def run(model, ids, train=False, opt=None, sch=None):
    model.train(train); tot = {"l1": 0., "l1s": 0., "acc": 0., "n": 0}
    order = ids[torch.randperm(len(ids))] if train else ids
    for i in range(0, len(order), 32):
        b = order[i:i+32]; x, m, y = X[b].to(dev), M[b].to(dev), Y[b].to(dev)
        if train: x = x + 0.05 * torch.randn_like(x)                   # sensor-noise augmentation
        with torch.set_grad_enabled(train):
            pm, lg = model(x)
            l1 = (pm - m).abs()
            loss = l1.mean() + 0.1 * nn.functional.cross_entropy(lg, y)
        if train: opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        sm = SPEECH[b].to(dev)[:, None, :].expand_as(l1)
        n = len(b); tot["n"] += n; tot["l1"] += l1.mean().item() * n
        tot["l1s"] += (l1[sm].mean().item()) * n; tot["acc"] += (lg.argmax(1) == y).float().sum().item()
    return {k: v / tot["n"] for k, v in tot.items() if k != "n"}

if __name__ == "__main__":
    # baselines (no learning of gesture->voice): global mean mel, and oracle class-mean mel
    te = idx[2]; trn = idx[0]
    gm = M[trn].mean(0, keepdim=True)
    cm = torch.stack([M[trn][Y[trn] == c].mean(0) for c in range(8)])
    b_glob = (M[te] - gm).abs().mean().item(); b_cls = (M[te] - cm[Y[te]]).abs().mean().item()
    print("baseline test L1 | global-mean mel: %.3f | oracle class-mean mel: %.3f" % (b_glob, b_cls))

    model = Gesture2Voice().to(dev); EPOCHS = 60
    print("params: %.2fM  device: %s" % (sum(p.numel() for p in model.parameters()) / 1e6, dev))
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=EPOCHS * ((len(idx[0]) + 31) // 32))
    hist, best, best_state, t0 = [], 1e9, None, time.time()
    for ep in range(EPOCHS):
        tr = run(model, idx[0], True, opt, sch)
        va = run(model, idx[1]); hist.append((tr["l1"], va["l1"], va["acc"]))
        if va["l1"] < best: best, best_state = va["l1"], {k: v.clone() for k, v in model.state_dict().items()}
        if ep % 5 == 0 or ep == EPOCHS - 1:
            print("ep %3d | train L1 %.3f | val L1 %.3f | val acc %.2f | %.0fs" % (ep, tr["l1"], va["l1"], va["acc"], time.time() - t0), flush=True)
    model.load_state_dict(best_state); torch.save(best_state, "ms3_model.pt")
    np.savez("ms3_history.npz", hist=np.array(hist), b_glob=b_glob, b_cls=b_cls)   # for slide figures
    for name, k in (("val", 1), ("test", 2)):
        r = run(model, idx[k]); print("%s | L1 all %.3f | L1 speech frames %.3f | word acc %.2f" % (name, r["l1"], r["l1s"], r["acc"]))

    # ---------- figures: loss curves + one test example (target vs generated mel) ----------
    h = np.array(hist); ep = np.arange(1, len(h) + 1)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    ax[0].plot(ep, h[:, 0], label="train L1"); ax[0].plot(ep, h[:, 1], label="val L1")
    ax[0].axhline(b_cls, ls="--", c="gray", label="oracle class-mean baseline")
    ax[0].axhline(b_glob, ls=":", c="gray", label="global-mean baseline")
    ax[0].set_xlabel("epoch"); ax[0].set_ylabel("L1 (z-scored log-mel)"); ax[0].legend(fontsize=7)
    ax[1].plot(ep, h[:, 2], c="g"); ax[1].set_xlabel("epoch"); ax[1].set_ylabel("val word accuracy (aux head)")
    plt.suptitle("Fig. 4 - Training: L1 loss vs. baselines, and validation word accuracy", fontsize=10)
    plt.tight_layout(); plt.savefig("fig4_training.png", dpi=130); plt.close()

    model.eval(); j = idx[2][int(np.where(Y[idx[2]].numpy() == CLASSES.index("thanks"))[0][0])]
    with torch.no_grad(): pm = model(X[j:j+1].to(dev))[0][0].cpu().numpy()
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for a, img, ttl in ((ax[0], M[j].numpy(), 'target "thanks"'), (ax[1], pm, "generated from movement")):
        a.imshow(img, origin="lower", aspect="auto", cmap="magma", extent=[0, 1.28, 0, 80], vmin=M[j].min(), vmax=M[j].max())
        a.set_title(ttl); a.set_xlabel("time (s)"); a.set_ylabel("mel bin")
    plt.suptitle('Fig. 5 - Held-out test word "thanks": target mel vs. mel generated from movement', fontsize=10)
    plt.tight_layout(); plt.savefig("fig5_pred_vs_target.png", dpi=130); plt.close()
