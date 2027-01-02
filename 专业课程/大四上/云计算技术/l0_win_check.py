import subprocess, time, urllib.request, os, sys
PROJ = r"C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验"
os.chdir(PROJ)
PY = os.path.abspath(".winvenv/Scripts/python.exe")
env = dict(os.environ, PLATFORM="windows-host", DB_DRIVER="sqlite",
           APP_GREETING="Hello from Windows 11 host!", APP_PORT="5050")
for i in (1, 2, 3):
    db = os.path.join("src", "messages.db")
    if os.path.exists(db): os.remove(db)
    log = open(os.path.join(os.environ["TEMP"], f"win_run{i}.log"), "w")
    t0 = time.time()
    p = subprocess.Popen([PY, "src/app.py"], env=env, stdout=log, stderr=subprocess.STDOUT)
    while True:
        try:
            urllib.request.urlopen("http://127.0.0.1:5050/api/healthz", timeout=1); break
        except Exception:
            if time.time() - t0 > 30: print("TIMEOUT"); sys.exit(1)
            time.sleep(0.05)
    t1 = time.time()
    rss = subprocess.run(["tasklist", "/FI", f"PID eq {p.pid}", "/FO", "CSV", "/NH"],
                         capture_output=True, text=True).stdout.strip()
    mem = rss.split(",")[-1].strip('"') if rss else "n/a"
    print(f"run{i} 启动到可服务: {t1-t0:.2f}s  进程内存: {mem}")
    print("   whoami:", urllib.request.urlopen("http://127.0.0.1:5050/api/whoami").read().decode())
    subprocess.run(["taskkill", "/F", "/PID", str(p.pid)], capture_output=True)
    p.wait(); log.close()
if os.path.exists(os.path.join("src", "messages.db")): os.remove(os.path.join("src", "messages.db"))
