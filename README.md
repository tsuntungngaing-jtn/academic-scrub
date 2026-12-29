# academic-scrub · 学术写作与原生图表

**2.1.0** · [技能入口](SKILL.md) · [写作](writing.md) · [绘图](figures.md) · [排版](layout.md) · [工具与参考](SOURCES.md) · [MIT](LICENSE)

用已有论文、研究记录和可核查的数据写中英文稿件。默认直接给成稿，保留限制、负结果、正式引用和必要披露。图和表由原软件直接生成。需要查找、筛选或核验新文献时，配合 [engineering-research-skill](https://github.com/tsuntungngaing-jtn/engineering-research-skill) 使用。

## 快速开始

全新安装到 Codex 的技能目录。已有同名目录请先备份，避免旧版模块和新版本混装。Cursor 用户将目标目录换成 `~/.cursor/skills/academic-scrub`。

```bash
git clone https://github.com/tsuntungngaing-jtn/academic-scrub.git ~/.codex/skills/academic-scrub
```

重新加载技能后试用以下任一任务。

> $academic-scrub 按现有证据改写摘要。去掉课程和评分要求，保留样本范围、负结果和引文。

> $academic-scrub 在原仿真工程中导出三种工况的云图。统一物理量、色标和视角，保留原图组。正文按单栏排版。

> $academic-scrub 只读检查稿件。核对表 2、图 3 和正文中的热阻、单位、分母及比较条件，不改文件。

## 如何处理原稿

| 场景 | 做法 |
|---|---|
| 论文、综述、翻译与回复审稿意见 | 按[写作指南](writing.md)核对论断所需的依据，保留术语、公式、宏、数字与引文键 |
| 作业和对话痕迹 | 看语境再处理。“按作业要求，本文比较了三种入口速度”可改成“本文比较了三种入口速度”。“作业调度”照常保留 |
| 防御性语言 | 删除空泛提醒，保留实质限制。例如将“我们并不声称两种方法的差异完全来自网格”具体写成“网格与时间步同时变化，两者的影响无法分离”，前提是记录证实二者同时变化 |
| 科研图表 | **原软件能直接出图、出表，就在原软件中完成，禁止另画一份。** API、宏可以调用源软件。统一样式在源端做，缺少访问权限时不能凭截图补画 |
| 排版和文件导出 | 先用目标模板。[默认版式](layout.md)仅补充未规定的项。原生表格保留可编辑单元格，文稿按[导出指南](export.md)检查 |
| 详细审计 | 仅在明确要求时提供问题定位、改稿、图表文字和保留理由，详见[语义终审](editorial-pass.md) |

## 两个仓库怎样配合

检索端交付[证据表](https://github.com/tsuntungngaing-jtn/engineering-research-skill/blob/main/engineering-research-skill/templates/EVIDENCE_LEDGER.md)。本技能按出处、访问级别、工况和证据方向写作。已有原稿或原始数据可直接处理，无需为润色额外检索。

例如[虚构算例](https://github.com/tsuntungngaing-jtn/engineering-research-skill/blob/main/engineering-research-skill/examples/EVIDENCE_LEDGER.md)只给出恒定流量下的一个热阻读数。可写“恒定流量下，算例 A 的热阻为 0.30 K/W”。另一条资料只有书目信息，不能据此推断恒定泵功下也有改善。

## 可选的离线工具

在本目录执行，使用 Python 3.9+ 标准库，无需联网。

```bash
python scripts/check.py draft.docx results.xlsx
python scripts/inspect_figures.py draft.docx results.xlsx figure.svg
python scripts/inspect_figures.py figure.png --width-mm 85 --json
python -B -m unittest discover -s tests -v
```

- [用语扫描](scripts/check.py)支持 TXT、MD、TeX、CSV、DOCX、PPTX、XLSX 和 SVG。定位页眉、替代文字、表格单元格、图表标题及缓存标签等。命中需人工判断，不自动删改。XML 位置是部件名与元素序号，不能当成页码。
- [图表检查](scripts/inspect_figures.py)统计 Office 表格对象、图表部件、媒体图片和外链，检查 SVG 的文本及位图线索。对独立 PNG、JPEG 读取像素，按实际放置宽度换算有效分辨率。XLSX 的普通区域不算正式表对象，部件数不等于页面上的出现次数。
- 两项检查均为只读，支持 `--json`。单个被解析的 XML 部件上限为 64 MiB。不能核实源软件身份、数据真实性、图片内文字、字体渲染或 PDF 页面质量。导出后仍需逐页检查。

## 版本与范围

[2.0.1 整合版](https://github.com/tsuntungngaing-jtn/academic-scrub/tree/v2.0.1)保留工程模块和原生出图规则。2.1.0 将检索、工程参数与建模资料归回工程仓库，写作端独立安装。两个仓库不需要互相复制源码。第三方项目仅作方法参考，详见[版本记录和取舍](SOURCES.md)。
