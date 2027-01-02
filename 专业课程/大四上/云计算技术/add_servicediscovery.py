# -*- coding: utf-8 -*-
"""在 5.3 对比分析中插入"服务发现与配置管理"段落（新 (5)），原 (5) 选型结论顺延为 (6)。"""
import copy
from docx import Document
from docx.oxml.ns import qn

P = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
doc = Document(P)

body_tpl = None      # 普通正文段模板（取 5.3 的 (1)）
target = None        # "（5）选型结论" 段
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith('（1）虚拟化层是启动开销的主要来源') and body_tpl is None:
        body_tpl = copy.deepcopy(p._p)
    if t.startswith('（5）选型结论'):
        target = p._p
assert body_tpl is not None and target is not None, '模板或目标缺失'

NEW = ('（5）服务发现与配置管理随编排需求逐层升级。compose 层面，容器间依靠 Docker 内置 DNS '
       '直接以服务名互访（实测 web 容器内 mysql 解析到 172.19.0.2），配置写在 compose 文件的 '
       'environment 段里，够用但难以按环境区分；K8s 层面，Service 提供稳定的虚拟 IP 与 DNS 名，'
       'StatefulSet 配合 headless Service 还能给出 mysql-0.mysql 这样的固定域名，ConfigMap/Secret '
       '则把配置与凭据从镜像中彻底剥离、可按命名空间管理——这正是 4.4 节验证的注入方式。两者解决的是'
       '同一个问题（"服务彼此在哪、配置从哪来"），只是 K8s 把答案做成了可声明、可版本化的 API 对象，'
       '代价就是多了一层需要理解和维护的抽象。')

new_el = copy.deepcopy(body_tpl)
rs = new_el.findall('.//' + qn('w:r'))
first = rs[0]
ts = first.findall(qn('w:t'))
ts[0].text = NEW
for extra in ts[1:]:
    first.remove(extra)
for r in rs[1:]:
    r.getparent().remove(r)

target.addprevious(new_el)

# 原 (5) 选型结论 → (6)
for p in doc.paragraphs:
    if p.text.strip().startswith('（5）选型结论'):
        for run in p.runs:
            if '（5）' in run.text:
                run.text = run.text.replace('（5）', '（6）', 1)
                break
        break

doc.save(P)
print('已插入服务发现段落并重编选型结论序号')
