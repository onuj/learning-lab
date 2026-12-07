import gzip
import json
import os
import random
import time
from datetime import datetime, timedelta
from pathlib import Path

random.seed(7)  # fixed seed: the "random" files are identical on every run,
out = Path("samples")  # so your output matches the output printed in the notes
out.mkdir(exist_ok=True)

# ---------- access.log: web server access log (nginx combined format + request time) ----------
ips = [
    "203.0.113.9",
    "198.51.100.24",
    "192.0.2.15",
    "203.0.113.77",
    "198.51.100.3",
    "10.0.4.18",
]
ip_weights = [30, 20, 15, 15, 10, 10]
paths = ["/", "/api/orders", "/api/users", "/api/login", "/healthz", "/static/app.js"]
t = datetime(2026, 12, 7, 10, 0, 0)
lines = []
for _ in range(300):
    t += timedelta(seconds=random.randint(0, 4))
    ip = random.choices(ips, ip_weights)[0]
    path = random.choice(paths)
    method = "POST" if path == "/api/login" else "GET"
    incident = datetime(2026, 12, 7, 10, 5) <= t < datetime(2026, 12, 7, 10, 7)
    if path in ("/api/orders", "/api/users") and incident:  # a two-minute outage
        status = random.choice([502, 502, 502, 504, 200])
    elif path == "/api/login":
        status = random.choice([200, 200, 401, 401, 403])
    else:
        status = random.choices([200, 304, 404, 500], [85, 8, 5, 2])[0]
    if status >= 500:
        seconds = round(random.uniform(0.9, 3.0), 3)
    else:
        seconds = round(random.uniform(0.005, 0.4), 3)
    size = random.randint(200, 5000)
    stamp = t.strftime("%d/%b/%Y:%H:%M:%S +0000")
    lines.append(
        f'{ip} - - [{stamp}] "{method} {path} HTTP/1.1" {status} {size} {seconds}'
    )
lines.insert(40, "")  # a blank line
lines.insert(120, "-- log rotated by logrotate --")  # a line that is not a request
(out / "access.log").write_text("\n".join(lines) + "\n")
with gzip.open(out / "access.log.1.gz", "wt") as f:  # an older, compressed log
    f.write("\n".join(lines[:60]) + "\n")

# ---------- app.log: application log ----------
services = ["payments", "orders", "auth", "inventory"]
messages = {
    "INFO": [
        "Request completed in {n} ms",
        "Cache refreshed, {n} keys",
        "Worker {n} started",
    ],
    "WARNING": ["Retry {r} of 3 for upstream inventory", "Slow query took {n} ms"],
    "ERROR": [
        "Connection to db-{d}:5432 timed out after {n} s",
        "Payment {n} declined: card expired",
        "Unhandled exception in worker {n}",
    ],
}
t = datetime(2026, 12, 7, 10, 0, 0)
lines = []
for _ in range(200):
    t += timedelta(milliseconds=random.randint(200, 6000))
    level = random.choices(["INFO", "WARNING", "ERROR"], [70, 15, 15])[0]
    msg = random.choice(messages[level]).format(
        n=random.randint(1, 900), d=random.randint(1, 3), r=random.randint(1, 3)
    )
    stamp = t.strftime("%Y-%m-%d %H:%M:%S") + f",{t.microsecond // 1000:03d}"
    req = f"{random.randrange(16**8):08x}"
    lines.append(
        f"{stamp} {level} [{random.choice(services)}] {msg} (request_id={req})"
    )
(out / "app.log").write_text("\n".join(lines) + "\n")

# ---------- auth.log: sshd lines, with one brute-force burst ----------
events = []
base = datetime(2026, 12, 7, 10, 0, 0)
for i in range(12):  # 12 failures in about 30 seconds: an attack
    events.append(
        (
            base + timedelta(minutes=3, seconds=i * 2.6),
            "Failed password for invalid user admin",
            "203.0.113.50",
        )
    )
for i in range(6):  # 6 failures spread over 10 minutes: someone forgot a password
    events.append(
        (
            base + timedelta(seconds=i * 110),
            "Failed password for jsmith",
            "198.51.100.99",
        )
    )
for i in range(5):
    events.append(
        (
            base + timedelta(seconds=45 + i * 130),
            "Accepted publickey for deploy",
            "10.0.4.18",
        )
    )
events.sort()
lines = []
for when, text, ip in events:
    pid = random.randint(2000, 9000)
    port = random.randint(40000, 60000)
    lines.append(
        f"Dec  7 {when:%H:%M:%S} web-1 sshd[{pid}]: {text} from {ip} port {port} ssh2"
    )
lines.insert(
    2, "Dec  7 10:01:00 web-1 CRON[811]: (root) CMD (run-parts /etc/cron.hourly)"
)
(out / "auth.log").write_text("\n".join(lines) + "\n")

# ---------- servers.csv: inventory, with the flaws real CSV files have ----------
(out / "servers.csv").write_text(
    "hostname,ip,env,role,cpu,memory_gb,owner\n"
    "web-1,10.0.1.11,prod,web,4,16,Web Team\n"
    "web-2,10.0.1.12,prod,web,4,16,Web Team\n"
    "web-3,10.0.1.13,prod ,web,4,16,Web Team\n"  # trailing space after prod
    'api-1,10.0.2.21,prod,api,8,32,"Platform, Core"\n'  # a comma inside a quoted field
    'api-2,10.0.2.22,prod,api,8,32,"Platform, Core"\n'
    "db-1,10.0.3.31,prod,db,16,128,Data\n"
    "db-2,10.0.3.32,prod,db,16,128,Data\n"
    "cache-1,10.0.4.41,prod,cache,4,,Data\n"  # memory_gb left blank
    "web-s1,10.1.1.11,staging,web,2,8,Web Team\n"
    'api-s1,10.1.2.21,staging,api,4,16,"Platform, Core"\n'
    "db-s1,10.1.3.31,staging,db,8,64,Data\n"
    'build-1,10.2.0.5,dev,ci,8,32,"Platform, Core"\n'
)

# ---------- costs.csv: daily cloud cost per team and service ----------
rows = ["date,team,service,cost_usd"]
for day in range(1, 8):
    for team in ["web", "platform", "data"]:
        for service in ["ec2", "s3", "rds"]:
            if random.random() < 0.8:
                rows.append(
                    f"2026-12-{day:02d},{team},{service},{random.uniform(5, 400):.2f}"
                )
rows.insert(20, "2026-12-03,data,rds,n/a")  # a bad value
(out / "costs.csv").write_text("\n".join(rows) + "\n")


# ---------- pods.json: shaped like `kubectl get pods -A -o json` ----------
def pod(name, ns, phase, containers=None):
    status = {"phase": phase}
    if containers is not None:
        status["containerStatuses"] = containers
    return {"metadata": {"name": name, "namespace": ns}, "status": status}


pods = {
    "apiVersion": "v1",
    "kind": "List",
    "items": [
        pod(
            "web-7d9f8-abcde",
            "prod",
            "Running",
            [
                {
                    "name": "web",
                    "ready": True,
                    "restartCount": 0,
                    "state": {"running": {}},
                }
            ],
        ),
        pod(
            "api-5c6b7-fghij",
            "prod",
            "Running",
            [
                {
                    "name": "api",
                    "ready": False,
                    "restartCount": 14,
                    "state": {"waiting": {"reason": "CrashLoopBackOff"}},
                }
            ],
        ),
        pod(
            "worker-66d4-klmno", "prod", "Pending"
        ),  # not scheduled: no containerStatuses key
        pod(
            "batch-28391-pqrst",
            "jobs",
            "Succeeded",
            [
                {
                    "name": "batch",
                    "ready": False,
                    "restartCount": 0,
                    "state": {"terminated": {"reason": "Completed"}},
                }
            ],
        ),
        pod(
            "cache-0",
            "prod",
            "Running",
            [
                {
                    "name": "redis",
                    "ready": True,
                    "restartCount": 5,
                    "state": {"running": {}},
                }
            ],
        ),
        pod(
            "img-9f8d-uvwxy",
            "staging",
            "Pending",
            [
                {
                    "name": "img",
                    "ready": False,
                    "restartCount": 0,
                    "state": {"waiting": {"reason": "ImagePullBackOff"}},
                }
            ],
        ),
    ],
}
(out / "pods.json").write_text(json.dumps(pods, indent=2) + "\n")

# ---------- events.jsonl: one JSON object per line ----------
t = datetime(2026, 12, 7, 10, 0, 0)
lines = []
for _ in range(60):
    t += timedelta(seconds=random.randint(1, 20))
    level = random.choices(["info", "warn", "error"], [70, 15, 15])[0]
    lines.append(
        json.dumps(
            {
                "ts": t.isoformat() + "Z",
                "service": random.choice(services),
                "level": level,
                "msg": "request failed" if level == "error" else "request ok",
                "latency_ms": random.randint(5, 2500 if level == "error" else 300),
            }
        )
    )
lines.insert(
    25, '{"ts": "2026-12-07T10:04:11Z", "service": "orders", "lev'
)  # a truncated line
(out / "events.jsonl").write_text("\n".join(lines) + "\n")

# ---------- env files and a template ----------
(out / "app.env").write_text(
    "# database\n"
    "DB_HOST=db-1.internal\n"
    "DB_PORT=5432\n"
    "export DB_USER=orders\n"
    'DB_OPTIONS="sslmode=require"\n'
    "\n"
    "# app\n"
    "LOG_LEVEL=info   \n"
    "FEATURE_FLAGS='beta,dark-mode'\n"
    "WORKERS=8\n"
)
(out / "app.staging.env").write_text(
    "DB_HOST=db-s1.internal\n"
    "DB_PORT=5432\n"
    "DB_USER=orders\n"
    "LOG_LEVEL=debug\n"
    "WORKERS=2\n"
    "DEBUG_TOOLBAR=on\n"
)
(out / "config.tmpl").write_text(
    "database_url = postgres://${DB_USER}@${DB_HOST}:${DB_PORT}/orders?${DB_OPTIONS}\n"
    "log_level    = ${LOG_LEVEL}\n"
    "workers      = ${WORKERS}\n"
)

# ---------- deploy.yaml: two Kubernetes objects in one file ----------
(out / "deploy.yaml").write_text(
    "apiVersion: apps/v1\n"
    "kind: Deployment\n"
    "metadata:\n"
    "  name: orders\n"
    "  namespace: prod\n"
    "spec:\n"
    "  replicas: 3\n"
    "  template:\n"
    "    spec:\n"
    "      containers:\n"
    "        - name: orders\n"
    "          image: registry.example.com/orders:1.14.2\n"
    "        - name: proxy\n"
    "          image: nginx\n"
    "        - name: log-shipper\n"
    "          image: fluent/fluent-bit:latest\n"
    "---\n"
    "apiVersion: v1\n"
    "kind: Service\n"
    "metadata:\n"
    "  name: orders\n"
    "  namespace: prod\n"
    "spec:\n"
    "  ports:\n"
    "    - port: 80\n"
    "      targetPort: 8080\n"
)

# ---------- plain text host lists ----------
(out / "hosts.txt").write_text(
    "# production web tier\n"
    "web-1.example.com\n"
    "WEB-2.example.com\n"
    "web-1.example.com\n"
    "\n"
    "  api-1.example.com  \n"
    "# databases\n"
    "db-1.example.com\n"
    "api-1.example.com\n"
)
(out / "servers_old.txt").write_text("web-1\nweb-2\napi-1\ndb-1\ncache-1\n")
(out / "servers_new.txt").write_text("web-1\nweb-2\nweb-3\napi-1\ndb-1\ndb-2\n")

# ---------- tree/: a small directory tree for the file-system questions ----------
tree = out / "tree"
(tree / "logs").mkdir(parents=True, exist_ok=True)
(tree / "backup").mkdir(exist_ok=True)
(tree / "report.txt").write_text("quarterly report\n" * 200)
(tree / "backup" / "report_copy.txt").write_text(
    "quarterly report\n" * 200
)  # duplicate content
(tree / "notes.txt").write_text("todo: rotate keys\n")
(tree / "backup" / "notes_old.txt").write_text(
    "todo: rotate keys\n"
)  # duplicate content
(tree / "data.bin").write_bytes(bytes(random.getrandbits(8) for _ in range(50_000)))
now = time.time()
for days_old in [1, 5, 20, 45, 90]:
    log = tree / "logs" / f"app-{days_old:02d}d.log"
    log.write_text(f"log from {days_old} days ago\n" * (days_old * 10))
    stamp = now - days_old * 86400
    os.utime(log, (stamp, stamp))  # set the modified time into the past

print(f"wrote {sum(1 for p in out.rglob('*') if p.is_file())} files under {out}/")
