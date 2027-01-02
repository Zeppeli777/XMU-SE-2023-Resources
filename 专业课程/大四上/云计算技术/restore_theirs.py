# -*- coding: utf-8 -*-
"""还原用户手工编辑的最终版：以我的最终版为底版，逐字应用他们的全部改动。
原则：他们的文字/图/编号一律照原样，不做任何"顺手修正"。"""
import copy
from docx import Document
from docx.shared import Cm
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

SRC = r'C:\Users\86158\Desktop\cloud-compute\report_updated.docx'
OUT = r'C:\Users\86158\Desktop\cloud-compute\报告_你的最终版.docx'
STITCH = r'C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验\screenshots\Windows补充验证\单容器与compose缝合图.png'

doc = Document(SRC)
paras = doc.paragraphs

# ============ 1. 文本改动（逐字照他们的） ============
EDITS = [
    # (匹配片段, 替换为)  —— run 级替换
    ('完成日期：2026年10月12日', '实验日期：2026 年9 月28 日'),
    ('是编排能力付出的“税”', '是编排能力付出的代价'),
    ('的顺序记录关键操作，全部命令与输出均为真实执行记录。', '的顺序记录关键操作。'),
    ('这可以通过一条命令直接验证——进入正在运行的 web 容器，把这三个变量打印出来（单引号不能省：它保证变量在容器内部展开，而不是在宿主机上展开后再传进去）：',
     '配置注入可以沟通过下方的命令验证——进入正在运行的web 容器，打印这三个变量。'),
    ('mysql messageboard ***        # 依次为 DB_HOST / DB_NAME / DB_PASSWORD（密码脱敏）——均来自环境变量注入，镜像内无硬编码',
     'mysql messageboard ***        # 均来自环境变量，镜像内无硬编码'),
    ('税款换来的是管理能力', '换来的是管理能力'),
    ('Windows 宿主机 0.51～0.54s', 'Windows 宿主机0.77～0.90s'),
    # 心得三段整段替换
    ('“想通”发生在对比 11s 与 0.21s 的那一刻。虚拟机冷启动要 11 秒，容器 0.21 秒就能服务，而宿主机直跑也只要 0.15 秒——0.06 秒的差价买来的是完整的环境隔离与“在任何机器上行为一致”。再看进程视图：宿主机 709 个进程、22 个网卡，虚拟机里只有 117 个进程、2 个网卡和自己的 6.8 内核。那一刻教科书上的“容器是共享内核的进程、虚拟机是完整操作系统”变成了一组自己亲手量出来的数字，也解释了为什么云厂商敢把成千上万个陌生租户的容器放在同一台物理机上，却仍然要用虚拟机把整机隔开——这两层隔离解决的根本不是同一个问题。',
     '通过本次实验让我理解了“容器是共享内核的进程、虚拟机是完整操作系统”，并明白为什么云厂商敢把成千上万个陌生租户的容器放在同一台物理机上，却仍然要用虚拟机把整机隔开——这两层隔离解决的根本不是同一个问题。'),
    ('K8s 给我的“麻烦”和“便利”同样具体。麻烦是真实的：七个 YAML、探针参数、digest 不匹配、hostPort 失败，第一次部署前有大约三分之二的时间在处理环境与镜像问题。便利也是真实的：删掉一个 Pod，8 秒后一切如常，103 次探测请求零失败；一条 scale 命令，4 个副本的流量分配自动完成。在 compose 里同样的事要靠人盯着。我由此理解了它适合的场景——多副本、需要自愈、频繁发布、配置繁多的业务；对单机单应用，它是杀鸡用了牛刀，1.45GiB 的控制面常驻内存就是那把牛刀的日常开销。',
     '对K8s 我则体会到它的麻烦和便利。一方面，会遇到很多YAML、探针参数、digest 不匹配、hostPort 失败的问题，第一次部署前有大约三分之二的时间在处理环境与镜像问题。另一方面：删掉一个Pod，一切如常，一百多次探测请求零失败；一条scale 命令，可以让4 个副本的流量分配自动完成。在compose 里同样的事要靠人盯着。我由此理解了它适合的场景——多副本、需要自愈、频繁发布、配置繁多的业务。对单机单应用而言，1.45GiB 的控制面常驻内存还是太大了。'),
    ('这次实验刷新了我对“云原生”的理解。它不是一个可以安装的软件，而是一套把可靠性工程化的约定：健康检查要真的触碰依赖（healthz 帮我在一分钟内发现了漏建表）、配置不进镜像（换层部署时同一镜像原样可用）、状态放 PVC（删 Pod 不丢数据）、副本与调度交给声明式 API。这些约定单看每一条都不起眼，叠加起来才是“应用可以在任何云上被调度、重建、扩容”的基础。云厂商的 K8s 节点跑在虚拟机里、虚拟机跑在物理机里——这次我把这条叠层链路亲手搭了一遍，对“云的底座”有了具体的体感。',
     '这次实验刷新了我对“云原生”的理解。它是一套把可靠性工程化的约定：健康检查要触碰依赖（healthz 帮我在一分钟内发现了漏建表）、配置不进镜像（换层部署时同一镜像原样可用）、状态放PVC（删Pod 不丢数据）、副本与调度交给声明式API。这些约定单看每一条都不起眼，叠加起来才是“应用可以在任何云上被调度、重建、扩容”的基础。这次把从宿主机到编排的每一层都亲手部署过一遍，对‘云的底座’有了具体的体感。'),
]

n_edit = 0
for p in paras:
    for run in p.runs:
        for old, new in EDITS:
            if old in run.text:
                run.text = run.text.replace(old, new)
                n_edit += 1
print(f'文本替换 {n_edit} 处（预期 10）')

# 删除两段：封面"配套工程文件"行、结尾"实验执行与报告整理日期"行
to_del = []
for p in paras:
    t = p.text.strip()
    if t.startswith('配套工程文件：') or t.startswith('实验执行与报告整理日期'):
        to_del.append(p)
for p in to_del:
    p._p.getparent().remove(p._p)
print(f'删除段落 {len(to_del)} 段（预期 2）')

# ============ 2. 图表改动 ============
import re
fig = {}
for i, p in enumerate(paras):
    m = re.match(r'^图 (\d+) ', p.text.strip())
    if m and 16 <= int(m.group(1)) <= 23:
        for j in range(i - 1, max(0, i - 4), -1):
            if paras[j]._p.findall('.//' + qn('w:drawing')):
                fig[int(m.group(1))] = (p, paras[j])
                break
assert sorted(fig) == list(range(16, 24)), sorted(fig)

def replace_picture(pic_par, img):
    p_el = pic_par._p
    for r in p_el.findall('.//' + qn('w:r')):
        for d in r.findall(qn('w:drawing')):
            r.remove(d)
    Paragraph(p_el, paras[0]._parent).add_run().add_picture(img, width=Cm(15.0))

def set_caption(cap_par, text):
    for run in cap_par.runs:
        run.text = ''
    cap_par.runs[0].text = text

# 2.1 图16 换缝合图 + 他们的题注
cap16, pic16 = fig[16]
replace_picture(pic16, STITCH)
set_caption(cap16, '图 16  单容器运行与compose 双容器就绪（22.9MiB；healthy 27.5s）')

# 2.2 删掉我的图17（compose 计时）和图23（前端留言提交）整对
for n in (17, 23):
    cap_par, pic_par = fig[n]
    cap_par._p.getparent().remove(cap_par._p)
    pic_par._p.getparent().remove(pic_par._p)

# 2.3 重编号：18→17, 19→18, 20→19, 21→20, 22→21（倒序）
for n in (22, 21, 20, 19, 18):
    cap_par = fig[n][0]
    for run in cap_par.runs:
        if run.text.strip().startswith(f'图 {n} '):
            run.text = run.text.replace(f'图 {n} ', f'图 {n - 1} ', 1)
            break

# 2.4 图21（原图22）题注换成他们的
for p in paras:
    if p.text.strip().startswith('图 21 '):
        set_caption(p, '图 21  （补）宿主机直跑留言板页面实测：当前实例、部署层次、存储驱动、欢迎语')
        break

# 2.5 引言范围照他们的（图13～图19，原样恢复）
for p in paras:
    if '见图 13～图 23' in p.text:
        for run in p.runs:
            if '见图 13～图 23' in run.text:
                run.text = run.text.replace('见图 13～图 23', '见图13～图19')
                break
        break

doc.save(OUT)
print('已保存', OUT)
