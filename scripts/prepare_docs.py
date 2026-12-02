#!/usr/bin/env python3
"""由仓库根目录 README.md 生成站点首页 docs/index.md（含英雄区与统计卡片），
并修正 docs/ 内部指向仓库根 README 的相对链接，使其同时兼容 GitHub 与 MkDocs。"""
import re, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# 1) docs 内部跨目录链接：../README.md / ../../README.md -> index.md
for md in DOCS.rglob("*.md"):
    if md.name == "index.md":
        continue
    s = md.read_text(encoding="utf-8")
    o = s
    depth = len(md.relative_to(DOCS).parts) - 1  # 所在子目录层数
    if depth >= 1:
        s = s.replace("(../../README.md)", "(../index.md)")
    else:
        s = s.replace("(../README.md)", "(index.md)")
    if s != o:
        md.write_text(s, encoding="utf-8")

# 2) 生成首页
readme = (ROOT / "README.md").read_text(encoding="utf-8")
# 去掉顶部标题（首页用英雄区代替）
readme = re.sub(r"^# .*?\n", "", readme, count=1)
# 去掉引用块副标题（英雄区已包含）
readme = readme.lstrip()
readme = re.sub(r"^> [^\n]*\n(?:>[^\n]*\n)*\n", "", readme)  # 去掉开头整段引用块
# 去掉 badges（英雄区重新排）
readme = re.sub(r"!\[.*?\]\(https://img\.shields\.io/.*?\)\n", "", readme)
# 去掉「在线阅读」一行（站点本身就是在线阅读）
readme = re.sub(r"^📖 \*\*在线阅读[^\n]*\n", "", readme, flags=re.M)
# 链接 docs/xxx.md -> xxx.md
readme = readme.replace("(docs/", "(")
# 站内目录里 README.md 链接指向目录索引页（MkDocs 中目录 README 已映射为 index）
readme = readme.replace("第一章-瑝珑篇/README.md", "第一章-瑝珑篇/")
readme = readme.replace("第二章-黎那汐塔篇/README.md", "第二章-黎那汐塔篇/")
readme = readme.replace("第三章-拉海洛篇/README.md", "第三章-拉海洛篇/")
readme = readme.replace("第四章-梦州篇/README.md", "第四章-梦州篇/")
readme = readme.replace("伴星任务/README.md", "伴星任务/")
# 第一个 "## 这本书是什么" 之前插入统计卡片
hero = """<div class="book-hero" markdown="0">

<h1>《鸣潮》剧情全书<br><span>漂泊者的来时路，一册收尽</span></h1>

<p>从 1.0「鸣潮往复，文明不屈」到 3.8「旧梦凋零的百合」——23 个版本、四章主线、全部伴星任务、危行任务与主要活动剧情，按时间与篇章整理成书。</p>

<div class="badges">
  <span class="badge green">版本覆盖 1.0 → 3.8</span>
  <span class="badge blue">主线 4 章 · 41 个任务单元</span>
  <span class="badge orange">伴星任务 12 角色 · 13 篇</span>
  <span class="badge red">剧情截至 2026-11-12（3.8）</span>
</div>

<div class="hero-cta">
  <a class="primary" href="00-导读-世界观与设定.md">从导读开始读</a>
  <a class="secondary" href="01-版本年表.md">查看版本年表</a>
  <a class="secondary" href="99-完整性核对表.md">完整性核对表</a>
</div>

</div>

<div class="book-stats" markdown="0">
  <a href="第一章-瑝珑篇/"><strong>1.0–1.3</strong><span>第一部 · 瑝珑篇</span></a>
  <a href="第二章-黎那汐塔篇/"><strong>2.0–2.8</strong><span>第二部 · 黎那汐塔篇</span></a>
  <a href="第三章-拉海洛篇/"><strong>3.0–3.4</strong><span>第三部 · 拉海洛篇</span></a>
  <a href="第四章-梦州篇/"><strong>3.5–3.8</strong><span>第四部 · 梦州篇</span></a>
  <a href="伴星任务/"><strong>13 篇</strong><span>伴星任务</span></a>
  <a href="危行任务.md"><strong>11 个</strong><span>危行任务</span></a>
  <a href="活动剧情/活动剧情-1.x.md"><strong>3 个时期</strong><span>活动剧情</span></a>
  <a href="角色索引.md"><strong>60+</strong><span>角色索引</span></a>
</div>

"""
readme = readme.lstrip()
readme = re.sub(r"^(?:---\s*\n)+", "", readme)  # 去掉开头残留的分隔线
readme = readme.replace("## 这本书是什么", hero + "## 这本书是什么", 1)
(DOCS / "index.md").write_text(readme, encoding="utf-8")
print("generated docs/index.md,", len(readme), "chars")
