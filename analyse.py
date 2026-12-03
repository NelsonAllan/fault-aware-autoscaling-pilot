import csv, datetime, statistics as st

RUNS = [("load1", "load"), ("fault1", "fault"), ("load2", "load"), ("fault2", "fault")]

def history(path):
    rows = [r for r in csv.DictReader(open(path)) if r["Name"] == "Aggregated" and r["95%"] != "N/A"]
    t0 = int(rows[0]["Timestamp"])
    return t0, [(int(r["Timestamp"]) - t0, float(r["Requests/s"]), float(r["95%"])) for r in rows]

def logger(path):
    out = {}
    for r in csv.DictReader(open(path)):
        ts = datetime.datetime.fromisoformat(r["time"]).timestamp()
        out.setdefault(r["hpa"], []).append((ts, int(r["replicas"]), int(r["cpu_pct"] or 0)))
    return out

def mean_rps(h, a, b):
    v = [x[1] for x in h if a <= x[0] < b]
    return st.mean(v) if v else float("nan")

for run, truth in RUNS:
    start, h = history(f"data/{run}_stats_history.csv")
    s = logger(f"data/{run}.csv")["productcatalogservice"]
    extra = sum((r - 1) * (s[i + 1][0] - t) for i, (t, r, c) in enumerate(s[:-1])) / 60
    scale_out = next(t for t, r, c in s if r > 1) - start
    base, before = mean_rps(h, 60, 180), mean_rps(h, scale_out - 45, scale_out)
    change = (before - base) / base * 100
    label = "LOAD" if change >= 30 else "FAULT"
    after = 200 if truth == "load" else 270
    p95 = sorted(x[2] for x in h if after <= x[0] < 600)
    print(f"{run}: rps {base:.1f}->{mean_rps(h, after, 600):.1f} ({change:+.0f}% before scale-out), "
          f"max replicas {max(x[1] for x in s)}, peak CPU {max(x[2] for x in s)}%, "
          f"extra replica-min {extra:.1f}, typical p95 {p95[len(p95)//2]:.0f} ms, "
          f"rule {label} ({'correct' if label == truth.upper() else 'WRONG'})")
