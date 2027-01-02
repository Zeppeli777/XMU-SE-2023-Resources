# -*- coding: utf-8 -*-
"""5.4 节图表手术（修正版）：
最终版式：图13 宿主机计时(新) | 图14 引擎 | 图15 构建 | 图16 单容器(换新图) | 图17 compose计时(新) |
          图18 compose接口 | 图19 WSL2隔离 | 图20 WSL2应用 | 图21 WSL容器 | 图22 前端页面 | 图23 前端留言
步骤：先换图+改说明 → 重编号(16~21 加2，13~15 加1，均倒序) → 插入两个新图对 → 引言/表格更新
"""
import copy, re
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

P = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
SHOTS = r'C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证'
doc = Document(P)
paras = doc.paragraphs

# ---------- 定位旧图（题注 + 前邻图片段） ----------
fig = {}
for i, p in enumerate(paras):
    m = re.match(r'^图 (\d+) ', p.text.strip())
    if m and 13 <= int(m.group(1)) <= 21:
        for j in range(i - 1, max(0, i - 4), -1):
            if paras[j]._p.findall('.//' + qn('w:drawing')):
                fig[int(m.group(1))] = (p, paras[j])
                break
assert sorted(fig) == list(range(13, 22)), sorted(fig)
pic_tpl = copy.deepcopy(fig[13][1]._p)
cap_tpl = copy.deepcopy(fig[13][0]._p)

def rewrite_text(p_el, text):
    rs = p_el.findall('.//' + qn('w:r'))
    first = rs[0]
    ts = first.findall(qn('w:t'))
    ts[0].text = text
    for extra in ts[1:]:
        first.remove(extra)
    for r in rs[1:]:
        r.getparent().remove(r)

def make_pair(img, caption):
    p_el = copy.deepcopy(pic_tpl)
    for d in p_el.findall('.//' + qn('w:drawing')):
        d.getparent().remove(d)
    Paragraph(p_el, paras[0]._parent).add_run().add_picture(f'{SHOTS}\\{img}', width=Cm(15.0))
    c_el = copy.deepcopy(cap_tpl)
    rewrite_text(c_el, caption)
    return p_el, c_el

def replace_picture(pic_par, img):
    p_el = pic_par._p
    done = False
    for r in p_el.findall('.//' + qn('w:r')):
        for d in r.findall(qn('w:drawing')):
            r.remove(d)
            done = True
    assert done
    Paragraph(p_el, paras[0]._parent).add_run().add_picture(f'{SHOTS}\\{img}', width=Cm(15.0))

# ---------- 1) 旧图15：换图 + 改说明（趁编号未动） ----------
cap15, pic15 = fig[15]
replace_picture(pic15, '03_单容器运行.png')
for run in cap15.runs:
    if run.text.strip().startswith('图 15 '):
        run.text = '图 16  单容器直跑：启动 1.04s、接口验证与资源占用（22.93MiB）'
        break
else:
    raise SystemExit('未更新旧图15说明')
print('1) 旧图15 换图+改说明完成')

# ---------- 2) 重编号（倒序，先 +2 组后 +1 组） ----------
for n, shift in [(21, 2), (20, 2), (19, 2), (18, 2), (17, 2), (16, 2),
                 (15, 1), (14, 1), (13, 1)]:
    cap_par = fig[n][0]
    for run in cap_par.runs:
        if run.text.strip().startswith(f'图 {n} '):
            run.text = run.text.replace(f'图 {n} ', f'图 {n + shift} ', 1)
            break
print('2) 重编号完成: 16~21→18~23, 13~15→14~16')

# ---------- 3) 插入新图13（宿主机计时）到原图13(现图14) 图片段之前 ----------
p13, c13 = make_pair('12_宿主机直跑计时.png',
    '图 13  Windows 宿主机直跑：三轮启动计时（0.77 / 0.90 / 0.79s）与进程内存（38.3MB 工作集）')
fig[13][1]._p.addprevious(c13)
fig[13][1]._p.addprevious(p13)

# ---------- 4) 插入新图17（compose 计时）到现图16 题注之后 ----------
cap16_el = None
for p in doc.paragraphs:
    if p.text.strip().startswith('图 16  单容器直跑'):
        cap16_el = p._p
        break
assert cap16_el is not None
p17, c17 = make_pair('04_compose双容器.png',
    '图 17  docker-compose 从零到全部 healthy 27.5s（含 MySQL 初始化）与双容器状态')
cap16_el.addnext(c17)
cap16_el.addnext(p17)
print('3+4) 新图13/图17 已插入')

# ---------- 5) 引言图号范围 ----------
for p in doc.paragraphs:
    if '见图 13～图 21' in p.text:
        for run in p.runs:
            if '见图 13～图 21' in run.text:
                run.text = run.text.replace('见图 13～图 21', '见图 13～图 23')
                break
        break
print('5) 引言图号范围已更新')

# ---------- 6) 表格数字 ----------
tbl = None
for t in doc.tables:
    if t.rows[0].cells[0].text.strip() == '指标' and 'Windows 11 宿主机' in t.rows[0].cells[1].text:
        tbl = t
        break
assert tbl is not None

def set_cell(cell, text):
    p = cell.paragraphs[0]
    for r in p.runs[1:]:
        r._r.getparent().remove(r._r)
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)

plan = {
    '应用启动到可服务': {'Windows 11 宿主机': '0.77 / 0.90 / 0.79s（三轮）',
                        'Docker': '单容器 1.04s；compose 全部 healthy 27.5s'},
    '应用进程内存': {'Windows 11 宿主机': '38.3MB 工作集'},
}
for row in tbl.rows:
    label = row.cells[0].text.strip()
    if label in plan:
        for ci, cell in enumerate(row.cells[1:], 1):
            header = tbl.rows[0].cells[ci].text.strip()
            for key, text in plan[label].items():
                if key in header:
                    set_cell(cell, text)
                    print(f'6) 表格[{label}] → {text[:36]}')

doc.save(P)
print('已保存', P)
