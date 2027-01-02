# -*- coding: utf-8 -*-
"""5.4 节图表手术：
1) 图15 嵌入的是旧的非目标图（构建图重复）→ 换成为新拍的 03_单容器运行.png， caption 更新
2) 新拍 04_compose双容器.png（compose 计时+ps）作为图17 插入
3) 新拍 12_宿主机直跑计时.png 作为图13 插入到最前
4) 原图13~图21 全部顺延为 图14~图23
5) 表格数字按新截图更新（0.77/0.90/0.79s、38.3MB、1.04s、27.5s）
6) 引言图号范围改为 图13～图23
"""
import copy
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

P = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
SHOTS = r'C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证'
doc = Document(P)

paras = doc.paragraphs

# ---------- 定位 ----------
def find_para(pred):
    for p in paras:
        if pred(p.text.strip()):
            return p
    return None

# 图题段与其前的图片段
fig_caps = {}   # n -> (caption_par, picture_par)
for i, p in enumerate(paras):
    t = p.text.strip()
    for n in range(13, 22):
        if t.startswith(f'图 {n} '):
            # 图片段是前面最近含 drawing 的段落
            for j in range(i - 1, max(0, i - 4), -1):
                if paras[j]._p.findall('.//' + qn('w:drawing')):
                    fig_caps[n] = (p, paras[j])
                    break
            break
assert len(fig_caps) == 9, f'定位到 {len(fig_caps)} 组图'

pic_tpl = copy.deepcopy(fig_caps[13][1]._p)
cap_tpl = copy.deepcopy(fig_caps[13][0]._p)

def rewrite_para_text(p_el, text):
    rs = p_el.findall('.//' + qn('w:r'))
    first = rs[0]
    ts = first.findall(qn('w:t'))
    ts[0].text = text
    for extra in ts[1:]:
        first.remove(extra)
    for r in rs[1:]:
        r.getparent().remove(r)

def make_figure_elements(img_name, caption):
    p_el = copy.deepcopy(pic_tpl)
    for d in p_el.findall('.//' + qn('w:drawing')):
        d.getparent().remove(d)
    para = Paragraph(p_el, paras[0]._parent)
    para.add_run().add_picture(f'{SHOTS}\\{img_name}', width=Cm(15.0))
    c_el = copy.deepcopy(cap_tpl)
    rewrite_para_text(c_el, caption)
    return p_el, c_el

def replace_picture(pic_par, img_name):
    """把图片段里的 drawing 换成新图"""
    p_el = pic_par._p
    runs = p_el.findall('.//' + qn('w:r'))
    done = False
    for r in runs:
        for d in r.findall(qn('w:drawing')):
            r.remove(d)
            done = True
    assert done, '未找到 drawing'
    para = Paragraph(p_el, paras[0]._parent)
    para.add_run().add_picture(f'{SHOTS}\\{img_name}', width=Cm(15.0))

# ---------- 1) 重编号：图21→23 ... 图13→14（倒序） ----------
for n in range(21, 12, -1):
    cap_par, _ = fig_caps[n]
    for run in cap_par.runs:
        if run.text.strip().startswith(f'图 {n} '):
            run.text = run.text.replace(f'图 {n} ', f'图 {n + 2} ', 1)
            break
print('重编号完成: 图13~21 → 图14~23')

# ---------- 2) 图15（现图16）换图 + 改说明 ----------
cap15, pic15 = fig_caps[15]
replace_picture(pic15, '03_单容器运行.png')
for run in cap15.runs:
    if run.text.strip().startswith('图 15 '):
        run.text = '图 16  单容器直跑：启动 1.04s、接口验证与资源占用（22.93MiB）'
        break
print('图16 图片已替换为 03_单容器运行.png')

# ---------- 3) 新图17：compose 计时 + ps（插在现图16 题注之后） ----------
p17, c17 = make_figure_elements('04_compose双容器.png',
    '图 17  docker-compose 从零到全部 healthy 27.5s（含 MySQL 初始化）与双容器状态')
cap15._p.addnext(c17)
cap15._p.addnext(p17)
print('已插入图17（compose 计时+ps）')

# ---------- 4) 新图13：宿主机计时（插在现图14/原图13 图片段之前） ----------
_, pic13 = fig_caps[13]
p13, c13 = make_figure_elements('12_宿主机直跑计时.png',
    '图 13  Windows 宿主机直跑：三轮启动计时（0.77 / 0.90 / 0.79s）与进程内存（38.3MB 工作集）')
pic13._p.addprevious(p13)
pic13._p.addprevious(c13)
print('已插入图13（宿主机计时+内存）')

# ---------- 5) 引言图号范围 ----------
for p in doc.paragraphs:
    if '见图 13～图 21' in p.text:
        for run in p.runs:
            if '见图 13～图 21' in run.text:
                run.text = run.text.replace('见图 13～图 21', '见图 13～图 23')
                break
        break
print('引言图号范围已更新')

# ---------- 6) 表格数字更新 ----------
tbl = None
for t in doc.tables:
    if t.rows[0].cells[0].text.strip() == '指标' and 'Windows 11 宿主机' in t.rows[0].cells[1].text:
        tbl = t
        break
assert tbl is not None, '未找到 5.4 表格'

def set_cell(cell, text):
    p = cell.paragraphs[0]
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)

updates = {
    '应用启动到可服务': {
        'Windows 11 宿主机': '0.77 / 0.90 / 0.79s（三轮）',
        'Docker': '单容器 1.04s；compose 全部 healthy 27.5s',
    },
    '应用进程内存': {
        'Windows 11 宿主机': '38.3MB 工作集',
    },
}
for row in tbl.rows:
    label = row.cells[0].text.strip()
    if label in updates:
        for col, text in updates[label].items():
            for cell in row.cells:
                head = tbl.rows[0].cells[row.cells.index(cell)].text if False else None
            for ci, cell in enumerate(row.cells):
                header = tbl.rows[0].cells[ci].text.strip()
                if any(col in header for _ in [0]):
                    set_cell(cell, text)
                    print(f'表格[{label}][{header[:20]}] → {text[:30]}')

doc.save(P)
print('已保存', P)
