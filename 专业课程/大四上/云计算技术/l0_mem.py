import subprocess, time, urllib.request, os, csv, io
PROJ = r"C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验"
os.chdir(PROJ)
PY = os.path.abspath(".winvenv/Scripts/python.exe")
env = dict(os.environ, PLATFORM="windows-host", DB_DRIVER="sqlite", APP_PORT="5050")
p = subprocess.Popen([PY, "src/app.py"], env=env,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
while True:
    try: urllib.request.urlopen("http://127.0.0.1:5050/api/healthz", timeout=1); break
    except Exception: time.sleep(0.05)
out = subprocess.run(["tasklist", "/FI", f"PID eq {p.pid}", "/FO", "CSV", "/NH"],
                     capture_output=True, text=True).stdout
rows = list(csv.reader(io.StringIO(out)))
if rows: print(f"进程: {rows[0][0]}  内存占用: {rows[0][-1]}")
else: print("no row", out)
subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], capture_output=True)
if os.path.exists(os.path.join("src","messages.db")): os.remove(os.path.join("src","messages.db"))
