"""python probe.py vectors/X.npz --out results/X     Same probe, folds, penalty choice and groups as ../p2_probe/probe.py (imported). CPU only."""
import argparse, importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location("p2", HERE + "/../p2_probe/probe.py"); p2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p2)
import numpy as np
from multiprocessing import Pool
from sklearn.metrics import roc_auc_score
def job(j):
    X, y, g, rep, seed, shuffle = j
    if not shuffle: return p2.cv(X, y, g, rep, seed)
    p = np.random.default_rng(seed).permutation(y); return np.array(roc_auc_score(p, p2.cv(X, p, g, 1, seed)))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("vectors"); ap.add_argument("--out", required=True); ap.add_argument("--procs", type=int, default=16); ap.add_argument("--repeats", type=int, default=10); ap.add_argument("--shuffles", type=int, default=50)
    ap.add_argument("--labels", default=HERE + "/../mc_test_v2/labels.tsv"); ap.add_argument("--groups", default=HERE + "/../p2_probe/groups.tsv"); a = ap.parse_args()
    V = dict(np.load(a.vectors)); at = {i: n for n, i in enumerate(V.pop("item_id"))}; grp = {r["item_id"]: r["group"] for r in p2.rd(a.groups)}; nl = V["pre"].shape[1]; mid = list(p2.middle(nl))
    lab = [r for r in p2.rd(a.labels) if r["set"] != "premodern" and r["era"] in ("old", "modern")]; out = {"layers": np.array(nl), "conds": np.array(list(V))}; J = {}
    for w in p2.WORDS:
        ids = [r["item_id"] for r in lab if r["word"] == w]; n = [at[i] for i in ids]; y = np.array([int(r["era"] == "modern") for r in lab if r["word"] == w]); g = np.array([grp[i] for i in ids])
        out[f"{w}|ids"], out[f"{w}|y"], out[f"{w}|g"] = np.array(ids), y, g
        for c in V:
            for l in range(nl): J[f"{w}|{c}@{l}"] = (V[c][n, l], y, g, a.repeats, 0, False)
            if c in ("target", "pre", "neutral:某某", "unrelated:父母"):
                for s in range(a.shuffles): J[f"{w}|{c}|shuffle{s}"] = (V[c][n, mid[len(mid) // 2]], y, g, 1, 1000 + s, True)
    ks = list(J); ks = [ks[i] for i in np.random.default_rng(0).permutation(len(ks))]; print(len(ks), "jobs", flush=True)
    with Pool(a.procs) as pool:
        for k, r in zip(ks, pool.imap(job, (J[k] for k in ks), chunksize=4)): out[k] = r
    np.savez_compressed(a.out + "_scores.npz", **out); print("done")
if __name__ == "__main__": main()
