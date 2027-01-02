# -*- coding: utf-8 -*-
"""3.2 节：为 docker exec 验证命令补一句过渡说明，并让输出行注释自解释。"""
import copy
from docx import Document
from docx.oxml.ns import qn

P = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
doc = Document(P)

LEADIN = ('这可以通过一条命令直接验证——进入正在运行的 web 容器，把这三个变量打印出来'
          '（单引号不能省：它保证变量在容器内部展开，而不是在宿主机上展开后再传进去）：')
NEW_COMMENT = ('mysql messageboard ***        # 依次为 DB_HOST / DB_NAME / DB_PASSWORD'
               '（密码脱敏）——均来自环境变量注入，镜像内无硬编码')

body_tpl = None
cmd_p = None
for i, p in enumerate(doc.paragraphs):
    t = p.text
    if 'docker exec messageboard-web' in t:
        cmd_p = p
    if t.startswith('Dockerfile 基于 python:3.12-slim') and body_tpl is None:
        body_tpl = copy.deepcopy(p._p)
assert cmd_p is not None and body_tpl is not None, '未找到目标段落'

# 1) 在命令段前插入过渡段（沿用正文样式）
lead = copy.deepcopy(body_tpl)
rs = lead.findall('.//' + qn('w:r'))
first = rs[0]
ts = first.findall(qn('w:t'))
ts[0].text = LEADIN
for extra in ts[1:]:
    first.remove(extra)
for r in rs[1:]:
    r.getparent().remove(r)
cmd_p._p.addprevious(lead)

# 2) 输出行注释自解释（保持原始输出文字不变）
done = False
for r in cmd_p.runs:
    if r.text.startswith('mysql messageboard ***'):
        r.text = NEW_COMMENT
        done = True
assert done, '未找到输出行'

doc.save(P)
print('已插入过渡说明并更新输出行注释')
