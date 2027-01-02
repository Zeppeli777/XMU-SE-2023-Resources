# -*- coding: utf-8 -*-
"""在 5.4 节末尾（图 19 之后）插入前端实测图 20/21，并把引言"图 13～图 19"改为"图 13～图 21"。"""
import copy
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn

P = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
SHOTS = r'C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证'
doc = Document(P)

pic_tpl = None
cap_tpl = None
cap19 = None
for p in doc.paragraphs:
    t = p.text.strip()
    if p._p.findall('.//' + qn('w:drawing')) and pic_tpl is None:
        pic_tpl = copy.deepcopy(p._p)
    if t.startswith('图 19 '):
        cap19 = p._p
    if t.startswith('图 13 '):
        cap_tpl = copy.deepcopy(p._p)
assert all(x is not None for x in (pic_tpl, cap_tpl, cap19)), '模板缺失'

def make_figure(img_name, caption):
    p_el = copy.deepcopy(pic_tpl)
    for d in p_el.findall('.//' + qn('w:drawing')):
        d.getparent().remove(d)
    from docx.text.paragraph import Paragraph
    para = Paragraph(p_el, doc.paragraphs[0]._parent)
    para.add_run().add_picture(f'{SHOTS}\\{img_name}', width=Cm(15.0))
    c_el = copy.deepcopy(cap_tpl)
    rs = c_el.findall('.//' + qn('w:r'))
    first = rs[0]
    ts = first.findall(qn('w:t'))
    ts[0].text = caption
    for extra in ts[1:]:
        first.remove(extra)
    for r in rs[1:]:
        r.getparent().remove(r)
    return p_el, c_el

new = []
for img, cap in [
    ('10_前端页面.png', '图 20  留言板页面实测：当前实例、部署层次、存储驱动、欢迎语均为运行时真实值（宿主机直跑）'),
    ('11_前端留言提交.png', '图 21  通过页面表单提交留言：新留言（20:44）立即出现在列表顶部，输入框自动清空'),
]:
    p_el, c_el = make_figure(img, cap)
    new += [p_el, c_el]

for el in new:
    cap19.addnext(el)  # 逆序插入会颠倒，改为顺序插入到 cap19 之后
    cap19 = el

# 修正：上面的循环顺序插入正确（每次插到最新元素之后）

# 更新引言图号范围
fixed = 0
for p in doc.paragraphs:
    if '见图 13～图 19' in p.text:
        for run in p.runs:
            if '见图 13～图 19' in run.text:
                run.text = run.text.replace('见图 13～图 19', '见图 13～图 21')
                fixed += 1
                break
assert fixed == 1, f'引言图号更新异常: {fixed}'

doc.save(P)
print('已插入图 20/21 并更新引言图号')
