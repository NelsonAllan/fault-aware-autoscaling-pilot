import csv, json, subprocess, sys, time, datetime

out = sys.argv[1]
end = time.time() + 660                      # 11 minutes
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time", "hpa", "replicas", "cpu_pct"])
    while time.time() < end:
        now = datetime.datetime.now().isoformat(timespec="seconds")
        r = subprocess.run(["kubectl", "get", "hpa", "-o", "json"],
                           capture_output=True, text=True)
        for h in json.loads(r.stdout)["items"]:
            st = h["status"]
            cpu = ""
            for m in st.get("currentMetrics") or []:
                cpu = m.get("resource", {}).get("current", {}).get("averageUtilization", "")
            w.writerow([now, h["metadata"]["name"], st.get("currentReplicas"), cpu])
        f.flush()
        print(now, "logged")
        time.sleep(15)