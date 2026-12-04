"""Pilot analysis (v2): regenerates Tables 9 and 10 of the proposal (version 2.0) from data/.

Windows (seconds after Locust start):
  baseline        60-180 s
  decision window 45 s ending at the first productcatalogservice scale-out (from the HPA log)
  after event     load runs 200-600 s (load step at 180 s); fault runs 270-600 s
The decision rule is applied retrospectively to recorded data; no controller acted on the cluster.
Request rates are Locust client-side (application-level) rates, not service-level rates.
"""
import csv, datetime, statistics as st

RUNS = [("load1", "load"), ("fault1", "fault"), ("load2", "load"), ("fault2", "fault")]
THRESHOLD = 0.30   # rise of 30% or more in request rate -> LOAD

def history(run):
    rows = [r for r in csv.DictReader(open(f"data/{run}_stats_history.csv"))
            if r["Name"] == "Aggregated" and r["95%"] != "N/A"]
    t0 = int(rows[0]["Timestamp"])
    return t0, [(int(r["Timestamp"]) - t0, float(r["Requests/s"]), float(r["95%"])) for r in rows]

def hpa_log(run, t0):
    out = {}
    for r in csv.DictReader(open(f"data/{run}.csv")):
        t = datetime.datetime.fromisoformat(r["time"]).timestamp() - t0
        out.setdefault(r["hpa"], []).append((t, int(r["replicas"]), int(r["cpu_pct"] or 0)))
    return out

def mean(h, a, b, i):
    return st.mean(x[i] for x in h if a <= x[0] < b)

def median(h, a, b, i):
    return st.median(x[i] for x in h if a <= x[0] < b)

def share_above(h, a, b, limit=500):
    v = [x[2] for x in h if a <= x[0] < b]
    return 100 * sum(1 for p in v if p > limit) / len(v)

print("run    | scale-out s | base rps | pre rps | change | rule  | truth | reps | peakCPU | extra rep-min | after rps | p95 med base->after | %s>500 base->after")
for run, truth in RUNS:
    t0, h = history(run)
    s = hpa_log(run, t0)["productcatalogservice"]
    so = next(t for t, n, c in s if n > s[0][1])
    base, pre = mean(h, 60, 180, 1), mean(h, so - 45, so, 1)
    ch = (pre - base) / base
    label = "LOAD" if ch >= THRESHOLD else "FAULT"
    extra = sum((n - 1) * (s[i + 1][0] - t) for i, (t, n, c) in enumerate(s[:-1])) / 60
    a = 200 if truth == "load" else 270
    print(f"{run:6} | {so:11.0f} | {base:8.2f} | {pre:7.2f} | {ch*100:+5.1f}% | {label:5} | {truth.upper():5} | "
          f"{s[0][1]}->{max(n for t,n,c in s)} | {max(c for t,n,c in s):7} | {extra:13.1f} | {mean(h,a,600,1):9.2f} | "
          f"{median(h,60,180,2):.0f}->{median(h,a,600,2):.0f} | {share_above(h,60,180):.0f}->{share_above(h,a,600):.0f}")