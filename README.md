# academic-scrub · 学术写作与原生图表

**2.2.0** · [技能入口](SKILL.md) · [样文取样与复核](reference-layout.md) · [写作](writing.md) · [绘图](figures.md) · [排版](layout.md) · [工具与参考](SOURCES.md) · [MIT](LICENSE)

用已有论文、研究记录和可核查的数据写中英文稿件。默认直接给成稿，保留限制、负结果、正式引用和必要披露。图和表由原软件直接生成。需要查找、筛选或核验新文献时，配合 [engineering-research-skill](https://github.com/tsuntungngaing-jtn/engineering-research-skill) 使用。

## 写论文先看一篇相近的高水平论文

1. **选样文。** 按目标刊物、文章类型、研究对象和图表类型，选择质量和可比性有依据的已发表论文。实际查看标题、正文、图、表所在页，记录 DOI 或稳定链接、页码与图表号。只拿到摘要时换可读候选。
2. **定样式。** 按用户要求及适用模板确定必选项，用样文补足栏宽、字体、字号、颜色、线宽、图例和表格样式。逐项区分规定、实测、估计和替代。源软件能完成的图表直接在源端设置。不能凭印象套用另一领域的样式。
3. **核成稿。** 按最终物理尺寸逐页复核。检查原生色标、分图标识、字号、表头、单位、数字和正文引用。内部保留测量记录、采用理由和未核实项，成稿之外简述参照及重要偏差。

例如机械工作台的设备图、载荷表和刚度曲线可分别看[同类论文的第 8、10 页](https://pdfs.semanticscholar.org/ce6c/91b255e92deb3fbe403fc67319f66086ecf9.pdf#page=8)。[取样示例](reference-layout.md)说明如何读出字号、表线和颜色用途。换研究方向或目标刊物时重新选样。

## 快速开始

全新安装到 Codex 的技能目录。已有同名目录请先备份，避免旧版模块和新版本混装。Cursor 用户将目标目录换成 `~/.cursor/skills/academic-scrub`。

```bash
git clone https://github.com/tsuntungngaing-jtn/academic-scrub.git ~/.codex/skills/academic-scrub
```

重新加载技能后试用以下任一任务。

> $academic-scrub 根据已有实验记录起草论文。先找同类正式论文，给出所参照的图表页，按目标期刊模板应用到原生图表和正文。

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
| 排版和文件导出 | 遵循[样文取样](reference-layout.md)和[原生输出规则](layout.md)。[备用参数](fallback-layout.md)只补仍缺依据的项目。原生表格保留可编辑单元格，文稿按[导出指南](export.md)检查 |
| 详细审计 | 仅在明确要求时提供问题定位、改稿、图表文字和保留理由，详见[语义终审](editorial-pass.md) |

## 两个仓库怎样配合

检索端交付[证据表](https://github.com/tsuntungngaing-jtn/engineering-research-skill/blob/main/engineering-research-skill/templates/EVIDENCE_LEDGER.md)。本技能按出处、访问级别、工况和证据方向写作。仅润色、翻译或原样导出不额外检索。成篇写作和图表设计即使已有研究数据，也先定位可比样文。检索端可协助找出版方和可读全文，写作端负责看版面、选择参数并复查实际导出件。无法联网时先看用户材料和本地样文，缺失项如实注明，继续完成可做部分。

例如[虚构算例](https://github.com/tsuntungngaing-jtn/engineering-research-skill/blob/main/engineering-research-skill/examples/EVIDENCE_LEDGER.md)只给出恒定流量下的一个热阻读数。可写“恒定流量下，算例 A 的热阻为 0.30 K/W”。另一条资料只有书目信息，不能据此推断恒定泵功下也有改善。

## 版式测量与执行记录

[PDF 版式测量](scripts/measure_layout.py)在本地读取指定物理页。需 Python 和可导入 `pymupdf` 的 PyMuPDF。以下示例在技能目录执行，PDF 与记录保存在仓库外的任务目录。第一页按 PDF 文件的物理页计数，可用逗号和区间选页。

```bash
python scripts/measure_layout.py ../project/reference.pdf --pages 2,8,10 --output ../project/reference-layout.json
python scripts/measure_layout.py ../project/proof.pdf --output ../project/proof-layout.json
```

省略 `--pages` 测全部页，省略 `--output` 写到标准输出。现有文件不会被覆盖。JSON 保存输入文件摘要、工具版本、页码、文字样式和定位样本、矢量线条与填色、位图尺寸及边界，不摘录正文。`intersects_page` 标记图片边界是否与页面相交，实际可见范围另看渲染。版式文件改变后须复测。工具不在后台运行，测量记录只能说明哪些文件、哪些页被处理过。

用[稿外记录格式](reference-layout.md)把参照和成稿的页面对应起来。扫描件、转曲文字、位图内字号以及裁切后的可见区域需另查。PDF 对象统计不能判断期刊质量或图表可读性。工具不可用时照样看实际页面，标明人工取样或无法确认的部分。

## 其他离线工具

下列用语扫描和图表结构检查只需 Python 3.9+ 标准库。测试集在没有 PyMuPDF 时会跳过依赖它的用例。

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

2.2.0 将查阅相近论文、记录图表和字体依据、复核成稿列为成篇写作和排版的默认流程。新增 PDF 实测工具，沿用原有用语和图表检查接口。

[2.0.1 整合版](https://github.com/tsuntungngaing-jtn/academic-scrub/tree/v2.0.1)保留工程模块和原生出图规则。2.1.0 将检索、工程参数与建模资料归回工程仓库，写作端独立安装。两个仓库不需要互相复制源码。第三方项目仅作方法参考，详见[版本记录和取舍](SOURCES.md)。
