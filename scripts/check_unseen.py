"""Controller candidates on scenarios they were not tuned on (AGENTS.md): random runs inside
sim.ROBUST's bounds from another seed, and the ROBUST runs three times over with the pendulum's
inertia and mass and the cart's mass nudged by up to 0.5 % (a re-slice's worth: REPORT.md, P17). The best candidate on
the tuning runs has failed 1 in 5 of these. None has passed every one of a thousand: compare a new
candidate with the one in sim.CANDIDATES on the same runs, and look at how the failures end (never
up is harmless; the cart past the soft limit is not).

Run: python scripts/check_unseen.py [n] [seed] [candidates.jsonl]     (400, 777, sim.CANDIDATES)
candidates.jsonl: one JSON object a line, as tune_controller.py takes them.
"""
import json
import multiprocessing as mp
import random
import sys

import sim

_M = None


def _init(m):
    global _M
    _M = m


def _run(job):
    ci, cand, kind, (scale, sc, push, th0) = job
    r = sim.simulate(sim._plant(_M, scale), sim.gains(_M, cand), sc, push=push, theta0=th0)
    return ci, kind, r["ok"], r["x_max"], r["t_catch"], r["margin"]


NUDGE_SEEDS = (99, 100, 101)


def nudged(seed):
    """sim.ROBUST with the pendulum's inertia and mass and the cart's mass each off by up to 0.5 %."""
    rng = random.Random(seed)
    runs = []
    for scale, sc, push, th0 in sim.ROBUST:
        scale = dict(scale)
        for k in ("J", "m_p", "m_eff"):
            scale[k] = scale.get(k, 1.0) * rng.uniform(0.995, 1.005)
        runs.append((scale, sc, push, th0))
    return runs


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 777
    cands = list(sim.CANDIDATES)
    if len(sys.argv) > 3:
        with open(sys.argv[3]) as f:
            cands = [dict(c, q=tuple(c["q"]), catch=tuple(c["catch"]), kick=tuple(c["kick"]))
                     for c in map(json.loads, filter(str.strip, f))]
    m = sim.mass_model()
    runs = [("random", r) for r in sim.random_runs(n, seed)] + [("nudged", r) for s in NUDGE_SEEDS for r in nudged(s)]
    res = [[] for _ in cands]
    with mp.Pool(max(1, mp.cpu_count() - 1), initializer=_init, initargs=(m,)) as pool:
        for ci, *r in pool.imap_unordered(_run, [(ci, c, kind, r) for ci, c in enumerate(cands) for kind, r in runs],
                                          chunksize=8):
            res[ci].append(r)
    ok = True
    for ci, (cand, rs) in enumerate(zip(cands, res)):
        fails = [r for r in rs if not r[1]]
        ok = ok and not fails
        count = {kind: (sum(1 for r in rs if r[0] == kind and r[1]), sum(1 for r in rs if r[0] == kind))
                 for kind in ("random", "nudged")}
        hunt = sim.hunting(m, sim.gains(m, cand))["at_goal"]
        print(f"candidate {ci} (a_max {cand['a_max']}, pump {cand['pump']}): random {count['random'][0]}/{count['random'][1]}, "
              f"nudged {count['nudged'][0]}/{count['nudged'][1]}; passing runs: cart within {max(r[2] for r in rs if r[1]) * 1000:.0f} mm, "
              f"upright by {max(r[3] for r in rs if r[1]):.2f} s, force margin {min(r[4] for r in rs if r[1]):.2f} N; "
              f"hunting at the goal {hunt['theta_pp_deg']} deg, {hunt['cart_pp_mm']} mm")
        for kind, _, x, t, margin in fails:
            why = "never upright in time" if t is None else "force" if margin < 0.0 else "cart too far or fell"
            print(f"    {kind} run failed ({why}): cart to {x * 1000:.0f} mm, upright at {t}, margin {margin:.2f} N")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
