# -*- coding: utf-8 -*-
"""向 report.docx 插入 5.4 跨平台补充验证章节（Windows 11 + WSL2 实测数据 + 真实截图）。
做法：深度复制报告中现有段落/表格元素以继承格式，再改写文字，统一插入到"六、问题与分析"之前。"""
import copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

SRC = r'C:\Users\86158\Desktop\cloud-compute\学号姓名作业四.backup.docx'
OUT = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
SHOTS = r'C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证'

doc = Document(SRC)
body = doc.element.body

# ---------- 找到模板元素 ----------
h2_tpl = None      # "5.3 对比分析" 二级标题
body_tpl = None    # 普通正文段
cap_tpl = None     # 图题段（"图 8 ..."）
pic_tpl = None     # 图片段
target = None      # "六、问题与分析" 标题
env_tbl = None     # 环境与工具表
abl_tbl = None     # 消融数据表（5列）

for p in doc.paragraphs:
    t = p.text.strip()
    if t == '5.3 对比分析':
        h2_tpl = copy.deepcopy(p._p)
    if t.startswith('（1）虚拟化层是启动开销的主要来源'):
        if body_tpl is None:
            body_tpl = copy.deepcopy(p._p)
    if t.startswith('图 8 '):
        cap_tpl = copy.deepcopy(p._p)
    if t.startswith('六、问题与分析'):
        target = p._p

for p in doc.paragraphs:
    if p._p.findall('.//' + qn('w:drawing')):
        pic_tpl = copy.deepcopy(p._p)
        break

for tbl in doc.tables:
    head = tbl.rows[0].cells[0].text.strip()
    if head == '指标' and 'L0' in tbl.rows[0].cells[1].text:
        abl_tbl = tbl
    if head == '类别' and '宿主机' in tbl.rows[1].cells[0].text:
        env_tbl = tbl

assert all(x is not None for x in (h2_tpl, body_tpl, cap_tpl, pic_tpl, target, abl_tbl, env_tbl)), '模板缺失'
print('模板元素全部找到')

# ---------- 工具函数 ----------
def rewrite_para(p_el, text):
    """保留段落格式，把文字替换为 text（保留第一个 run 的字符格式）"""
    rs = p_el.findall('.//' + qn('w:r'))
    assert rs, '段落没有 run'
    first = rs[0]
    ts = first.findall(qn('w:t'))
    if ts:
        ts[0].text = text
        for extra in ts[1:]:
            first.remove(extra)
    else:
        t = first.makeelement(qn('w:t'), {})
        t.text = text
        first.append(t)
    for r in rs[1:]:
        r.getparent().remove(r)

def make_para(template, text):
    el = copy.deepcopy(template)
    rewrite_para(el, text)
    return el

def make_figure(img_name, caption):
    """图片段（居中）+ 图题段"""
    p_el = copy.deepcopy(pic_tpl)
    # 清掉模板里的 drawing，只留 pPr
    for d in p_el.findall('.//' + qn('w:drawing')):
        d.getparent().remove(d)
    r = p_el.makeelement(qn('w:r'), {})
    p_el.append(r)
    from docx.text.paragraph import Paragraph
    para = Paragraph(p_el, doc.paragraphs[0]._parent)
    run = para.add_run()
    run.add_picture(f'{SHOTS}\\{img_name}', width=Cm(15.0))
    c_el = make_para(cap_tpl, caption)
    return p_el, c_el

def set_cell_text(tc, text):
    rs = tc.findall('.//' + qn('w:r'))
    if not rs:
        return
    first = rs[0]
    ts = first.findall(qn('w:t'))
    if ts:
        ts[0].text = text
        for extra in ts[1:]:
            first.remove(extra)
    else:
        t = first.makeelement(qn('w:t'), {})
        t.text = text
        first.append(t)
    for r in rs[1:]:
        r.getparent().remove(r)

new_elems = []  # (element, kind) kind: 'p' 或 'tbl'

def P(text):
    new_elems.append((make_para(body_tpl, text), 'p'))

def H(text):
    new_elems.append((make_para(h2_tpl, text), 'p'))

def FIG(img, caption):
    p_el, c_el = make_figure(img, caption)
    new_elems.append((p_el, 'p'))
    new_elems.append((c_el, 'p'))

# ---------- 5.4 章节内容 ----------
H('5.4 跨平台补充验证：Windows 11 与 WSL2（同一工程文件零改动复跑）')

P('为验证工程文件的可移植性，在 Windows 11 家庭版（x64，16GB 内存）上对 src/、docker/、k8s/ 未做任何修改地复跑了三个层次：宿主机直跑（sqlite）、WSL2 Ubuntu 24.04 内直跑、Docker Desktop 构建镜像后分别以单容器与 docker-compose 编排运行；另在 WSL2 内独立安装 Docker Engine 29.1.3 运行同一镜像，与 Docker Desktop（29.0.1）对照。以下数据均为本机实测（操作截图见图 13～图 19），与 5.2 节的 Mac 数据并列时需注意平台与架构差异。')

# ---- 表格：复制消融数据表（5列），删 1 列、删 2 行，改 4 列 7 行 ----
tbl_el = copy.deepcopy(abl_tbl._tbl)
grid = tbl_el.find(qn('w:tblGrid'))
gcs = grid.findall(qn('w:gridCol'))
# 列宽按 5/4 放大后删掉最后一列
for gc in gcs[:-1]:
    gc.set(qn('w:w'), str(int(int(gc.get(qn('w:w'))) * 5 // 4)))
grid.remove(gcs[-1])
rows = tbl_el.findall(qn('w:tr'))
for tr in rows:
    tcs = tr.findall(qn('w:tc'))
    last = tcs[-1]
    tcpr = last.find(qn('w:tcPr'))
    if tcpr is not None:
        tcw = tcpr.find(qn('w:tcW'))
        if tcw is not None:
            tcw.set(qn('w:w'), str(int(int(tcw.get(qn('w:w'))) * 5 // 4)))
    tr.remove(last)
# 删掉最后 3 个数据行（保留表头 + 6 数据行）
for tr in rows[-3:]:
    tbl_el.remove(tr)

table_data = [
    ('指标', 'Windows 11 宿主机', 'WSL2（Ubuntu 24.04）', 'Docker（Desktop 29.0.1 ／ WSL 引擎 29.1.3）'),
    ('应用启动到可服务', '0.51 / 0.52 / 0.54s（三轮）', '0.16 / 0.21s（前两轮）', '单容器 0.55s；compose 全部 healthy 27.3s'),
    ('应用进程内存', '37.1MB 工作集', '31.8MB RSS', 'web 22.9～26.3MiB'),
    ('镜像体积（amd64）', '—', '—', '198MB ／ 内容 48.4MB（Mac arm64 为 222MB ／ 48.6MB）'),
    ('双容器内存', '—', '—', 'web 26.3MiB + mysql 399.7MiB（Mac 为 458MiB）'),
    ('容器网络', '—', '—', 'mysql 解析到 172.19.0.2（Mac 为 192.168.107.2）'),
    ('内核与进程视图', '共享 Windows 11 内核', '独立 Linux 6.6.87.2-WSL2 内核；36 进程 ／ 2 网卡', '与 WSL2 共内核；x86_64 ／ overlayfs'),
]
trs = tbl_el.findall(qn('w:tr'))
assert len(trs) == len(table_data), f'行数不符: {len(trs)}'
for tr, row_data in zip(trs, table_data):
    for tc, text in zip(tr.findall(qn('w:tc')), row_data):
        set_cell_text(tc, text)
new_elems.append((tbl_el, 'tbl'))

P('（1）跨平台一致性。同一份代码与配置在三个环境全部一次跑通：/api/whoami 各自返回正确的实例标识（宿主机主机名或容器短 ID），留言经 sqlite 与 MySQL 两条驱动均正确落库，中文在 utf8mb4 下显示正常。这验证了 3.2 节的设计——配置全部经环境变量注入、镜像内不保存环境差异，因此"换机器"对应用是透明的。')

P('（2）与 Mac 数据的对比。启动时间同处亚秒级：Windows 宿主机 0.51～0.54s 略高于 Mac 的 0.15s（Windows 进程创建开销更高），WSL2 的 0.16～0.21s 与 Mac 相当；镜像体积 amd64 198MB 小于 arm64 的 222MB，MySQL 容器内存 399.7MiB 小于 Mac 的 458MiB。这些是同应用跨架构、跨平台的固有差异，但不改变"容器启动接近宿主机直跑、虚拟化层才是主要开销"这一结论。')

P('（3）WSL2 的定位。WSL2 拥有独立内核（6.6.87.2-WSL2）与独立进程视图（36 进程、2 网卡），隔离形态与 L1 的 Lima 虚拟机同构；但其启动与资源开销接近容器，且与 Windows 文件系统互通——这正是作业建议中"路径 C"的形态，也是在 Windows 上获得 Linux 环境的最轻量方式。进一步在 WSL2 内安装 Docker Engine 29.1.3 构建同一 Dockerfile，所得镜像与 Docker Desktop 的构建结果体积一致（198MB ／ 48.4MB），也印证了容器镜像的跨引擎可移植性。')

FIG('01_Docker引擎就绪.png', '图 13  Docker Desktop 引擎信息（Client/Server 29.0.1，x86_64）')
FIG('02_镜像构建amd64.png', '图 14  同一 Dockerfile 在 Windows amd64 构建镜像（198MB ／ 48.4MB）')
FIG('03_单容器运行.png', '图 15  单容器运行与 compose 双容器就绪（22.9MiB；healthy 27.3s）')
FIG('05_容器间通信与资源.png', '图 16  compose 接口验证与容器间通信（mysql 解析 172.19.0.2，跨容器查表中文正常）')
FIG('06_WSL2隔离性视图.png', '图 17  WSL2 隔离性视图（独立 WSL2 内核，36 进程 ／ 2 网卡）')
FIG('07_WSL2内运行应用.png', '图 18  WSL2 内运行应用（启动 0.16s，RSS 31.8MB）')
FIG('09_WSL内运行容器.png', '图 19  WSL 内 Docker Engine 29.1.3 运行容器（镜像 198MB，22.56MiB）')

# ---------- 插入到"六、问题与分析"之前 ----------
for el, kind in new_elems:
    target.addprevious(el)
print(f'已插入 {len(new_elems)} 个元素')

# ---------- 摘要追加一句 ----------
for p in doc.paragraphs:
    if p.text.strip().startswith('本实验在同一台 Apple Silicon'):
        p.add_run('另在 Windows 11 + WSL2 上对同一工程文件做了零改动复跑验证（见 5.4），跨平台数据可交叉印证。')
        print('摘要已更新')
        break

# ---------- 环境与工具表追加一行 ----------
last_row = env_tbl.rows[-1]
new_tr = copy.deepcopy(last_row._tr)
last_row._tr.addnext(new_tr)
cells = new_tr.findall(qn('w:tc'))
set_cell_text(cells[0], '补充验证平台')
set_cell_text(cells[1], 'Windows 11 家庭版 26200（x64 ／ 16GB）；WSL2 Ubuntu 24.04.3（内核 6.6.87.2-WSL2）；Docker Desktop 29.0.1（WSL2 后端）；WSL 内 Docker Engine 29.1.3')
print('环境表已追加一行')

doc.save(OUT)
print('已保存', OUT)
