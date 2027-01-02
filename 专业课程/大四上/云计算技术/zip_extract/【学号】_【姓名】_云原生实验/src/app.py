"""云原生留言板 —— 《云计算技术》作业四实验应用。

同一份代码适配四种部署层次（PLATFORM 环境变量标识当前层次）：
  L0 宿主机直跑 / L1 虚拟机  → DB_DRIVER=sqlite，零依赖文件存储
  L2 Docker 容器 / L3 K8s    → DB_DRIVER=mysql，连接信息全部由环境变量注入
"""
import os
import socket
import sqlite3
import time

from flask import Flask, g, jsonify, render_template, request

DB_DRIVER = os.getenv("DB_DRIVER", "sqlite")
SQLITE_PATH = os.getenv("SQLITE_PATH",
                        os.path.join(os.path.dirname(__file__), "messages.db"))
DB_HOST = os.getenv("DB_HOST", "mysql")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "messageboard")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
APP_GREETING = os.getenv("APP_GREETING", "Hello, Cloud Native!")
PLATFORM = os.getenv("PLATFORM", "host")
INSTANCE_ID = os.getenv("POD_NAME") or socket.gethostname()

app = Flask(__name__)


# ---------- 数据访问：同一套接口，sqlite / mysql 两种实现 ----------

def _db():
    """按当前驱动拿到连接（请求级复用）。"""
    if DB_DRIVER == "mysql":
        import pymysql
        if "mysql" not in g:
            g.mysql = pymysql.connect(
                host=DB_HOST, port=DB_PORT, user=DB_USER,
                password=DB_PASSWORD, database=DB_NAME,
                autocommit=True,
                cursorclass=pymysql.cursors.DictCursor)
            _ensure_mysql_schema(g.mysql)
        return g.mysql
    if "sqlite" not in g:
        conn = sqlite3.connect(SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " author VARCHAR(64) NOT NULL,"
            " content VARCHAR(512) NOT NULL,"
            " created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
        conn.commit()
        g.sqlite = conn
    return g.sqlite


_MYSQL_SCHEMA_READY = False


def _ensure_mysql_schema(conn):
    """mysql 分支同样要保证表存在（曾因漏掉这步导致 healthz 一直 503）。"""
    global _MYSQL_SCHEMA_READY
    if _MYSQL_SCHEMA_READY:
        return
    with conn.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            " id BIGINT AUTO_INCREMENT PRIMARY KEY,"
            " author VARCHAR(64) NOT NULL,"
            " content VARCHAR(512) NOT NULL,"
            " created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    _MYSQL_SCHEMA_READY = True


def wait_for_db(timeout=60):
    """容器/K8s 场景下数据库就绪通常晚于应用，启动时轮询等待。"""
    if DB_DRIVER != "mysql":
        return True
    import pymysql
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                            password=DB_PASSWORD, database=DB_NAME).close()
            return True
        except pymysql.err.MySQLError as exc:
            app.logger.warning("waiting for database: %s", exc)
            time.sleep(2)
    return False


def list_messages():
    conn = _db()
    if DB_DRIVER == "mysql":
        with conn.cursor() as cur:
            cur.execute("SELECT author, content, created_at "
                        "FROM messages ORDER BY id DESC LIMIT 100")
            return [dict(r) for r in cur.fetchall()]
    rows = conn.execute("SELECT author, content, created_at "
                        "FROM messages ORDER BY id DESC LIMIT 100").fetchall()
    return [dict(r) for r in rows]


def add_message(author, content):
    conn = _db()
    if DB_DRIVER == "mysql":
        with conn.cursor() as cur:
            cur.execute("INSERT INTO messages (author, content) VALUES (%s, %s)",
                        (author, content))
    else:
        conn.execute("INSERT INTO messages (author, content) VALUES (?, ?)",
                     (author, content))
        conn.commit()


# ---------- 路由 ----------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/whoami")
def whoami():
    """返回实例标识：多副本/多容器时用于观察请求被分发到哪个实例。"""
    return jsonify(instance=INSTANCE_ID, platform=PLATFORM,
                   driver=DB_DRIVER, greeting=APP_GREETING)


@app.route("/api/messages", methods=["GET", "POST"])
def messages():
    if request.method == "POST":
        data = request.get_json(silent=True) or request.form
        author = (data.get("author") or "匿名").strip()[:64]
        content = (data.get("content") or "").strip()[:512]
        if not content:
            return jsonify(error="content 不能为空"), 400
        add_message(author, content)
        return jsonify(status="created"), 201
    return jsonify(messages=list_messages())


@app.route("/api/healthz")
def healthz():
    try:
        list_messages()
        return jsonify(status="ok", instance=INSTANCE_ID)
    except Exception as exc:  # 探针要的是明确成败
        return jsonify(status="error", reason=str(exc)), 503


if __name__ == "__main__":
    print(f"[messageboard] platform={PLATFORM} instance={INSTANCE_ID} "
          f"db_driver={DB_DRIVER} db_host={DB_HOST}:{DB_PORT} greeting={APP_GREETING!r}")
    if not wait_for_db():
        raise SystemExit("database not reachable, giving up")
    app.run(host="0.0.0.0", port=int(os.getenv("APP_PORT", "5000")), threaded=True)
