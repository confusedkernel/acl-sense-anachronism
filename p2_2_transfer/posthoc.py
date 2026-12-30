"""POST HOC, 2026-12-30, after seeing the P2.2 result: between-word transfer at the word itself minus at unrelated words / nothing added. Changes no reading."""
import transfer as t, numpy as np
from multiprocessing import Pool
V = dict(np.load("../p2_1_target_control/vectors/Qwen2.5-7B-Instruct.npz")); at = {i: n for n, i in enumerate(V["item_id"])}; mid = list(t.p2.middle(V["pre"].shape[1])); grp = {r["item_id"]: r["group"] for r in t.p2.rd("../p2_probe/groups.tsv")}
lab = [r for r in t.p2.rd("../mc_test_v2/labels.tsv") if r["set"] != "premodern" and r["era"] in ("old", "modern")]
D = {w: (np.array([at[r["item_id"]] for r in lab if r["word"] == w]), np.array([int(r["era"] == "modern") for r in lab if r["word"] == w]), np.array([grp[r["item_id"]] for r in lab if r["word"] == w]), np.array([r["work"] for r in lab if r["word"] == w])) for w in ("經濟", "交通")}
if __name__ == "__main__":
    for name in ("all works", "test rows from the three 經世文 collections only"):
        R = []
        for a, b in (("經濟", "交通"), ("交通", "經濟")):
            (n, y, g, _), (m, z, h, wk) = D[a], D[b]; k = ~np.isin(g, h); q = np.ones(len(m), bool) if name == "all works" else np.array([w.startswith("皇朝經世文") for w in wk])
            J = [(V[c][n[k], l], y[k], g[k], V[c][m[q], l]) for c in t.C4 + ["pre"] for l in mid]
            with Pool(12) as p: s = p.map(t.across, J)
            P = {c: np.mean([t.pairs(s[i * len(mid) + j], z[q]) for j in range(len(mid))], 0) for i, c in enumerate(t.C4 + ["pre"])}; P["unrelated"] = np.mean([P[u] for u in t.UN], 0); R.append(t.boot(P, z[q], h[q]))
        e = lambda c: (R[0][c] + R[1][c]) / 2; print(name, "| target", t.F(e("target")), "| unrelated", t.F(e("unrelated")), "| target - unrelated", t.F(e("target") - e("unrelated")), "| target - pre", t.F(e("target") - e("pre")), "| target - unrelated per direction", t.F(R[0]["target"] - R[0]["unrelated"]), t.F(R[1]["target"] - R[1]["unrelated"]))
