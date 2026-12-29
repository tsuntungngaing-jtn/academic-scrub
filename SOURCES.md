# 方法来源与取舍 · 2.2.0

## 版式取样案例

[Stejskal 等的三轴工作台静刚度论文](https://www.mdpi.com/2076-3417/8/1/15)用于演示如何读取版面。[排版 PDF](https://pdfs.semanticscholar.org/ce6c/91b255e92deb3fbe403fc67319f66086ecf9.pdf)第 2、8、10 页分别用于核查正文、设备照片和表格、实验曲线。观察与适用范围见[版式取样](reference-layout.md)。每份新稿按主题另选参照。仓库不分发该论文、用户稿件、字体或原图。

## 2.1.0 引入的方法参考

2026-12-29 核对。按任务匹配程度、维护情况、步骤能否复核和依赖成本选取。Star 数为核对时的仓库快照，不能代表单项技能质量。日期为当时默认分支的提交日期（UTC），不是每个模块的更新时间。链接锁定到实际核对版本。

这些是设计参考。规则和辅助工具在本仓库实现，无需运行第三方安装脚本、获取第三方技能包或配置其模型服务。

| 参考技能 | 上游提交日期 | 仓库 Star | 采用的做法 |
|---|---|---:|---|
| [K-Dense-AI / scientific-writing](https://github.com/K-Dense-AI/scientific-agent-skills/blob/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-writing/SKILL.md) | 2026-12-28 | 62,079 | 主张绑定证据，分开检查论文本身和投稿声明 |
| [Yuan1z0825 / nature-writing](https://github.com/Yuan1z0825/nature-skills/blob/6e09c67fd12bb7e9daa1b30acaa1ce8c4f57c3fc/skills/nature-writing/SKILL.md) | 2026-12-29 | 58,576 | 按起草、修订、投稿准备选择流程 |
| [GitZH-Chen / ai-paper-writing](https://github.com/GitZH-Chen/AI-Research-Skills/blob/0bf89d82bc2932118d2e6e4cf6cfd7942cad0e53/ai-paper-writing/SKILL.md) | 2026-05-01 | 3 | 保留 LaTeX 宏、分节和引文键，按投稿模板处理 |
| [Orchestra-Research / ml-paper-writing](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/773a52944ba4747a18bd4ae9ade53fff041adcbc/20-ml-paper-writing/ml-paper-writing/SKILL.md) | 2026-06-16 | 15,514 | 从研究记录提取贡献，逐项核实引用 |
| [Yila-AI / academic-humanizer](https://github.com/Yila-AI/awesome-research-skills/blob/d7dbf5e978680c9faaa48d396b145e6287881bc2/skills/academic-humanizer/SKILL.md) | 2026-10-21 | 178 | 按体裁和作者样稿保留术语与证据强度 |
| [blader / humanizer](https://github.com/blader/humanizer/blob/897c4c2d4ba6af94e842382c0a1df9fea419e121/SKILL.md) | 2026-12-28 | 85,503 | 清理通用套话后通读上下文，保护技术内容 |
| [ai4s-research / integrity-auditor](https://github.com/ai4s-research/ai4s-skills/blob/744ab2049a7b52ae726c43313468fd518b330980/skills/integrity-auditor/SKILL.md) | 2026-07-27 | 286 | 由原图、数字和论证三方面复核 |
| [Imbad0202 / academic-paper-reviewer](https://github.com/Imbad0202/academic-research-skills/blob/d6dd43153fb7540e4b141083332ab8de115af928/academic-paper-reviewer/SKILL.md) | 2026-12-28 | 62,078 | 区分实质性证据问题和表述问题，审稿意见逐项落实 |
| [K-Dense-AI / scientific-visualization](https://github.com/K-Dense-AI/scientific-agent-skills/blob/cf1d86a151032053f89089b79f24642240b754cb/skills/scientific-visualization/SKILL.md) | 2026-12-28 | 62,079 | 颜色和形状双重编码，检查缺测、误差线与实际输出尺寸 |
| [Yuan1z0825 / nature-figure](https://github.com/Yuan1z0825/nature-skills/blob/6e09c67fd12bb7e9daa1b30acaa1ce8c4f57c3fc/skills/nature-figure/SKILL.md) | 2026-12-29 | 58,576 | 区分审查、修订、生成和导出，先识别现有工具与源文件 |
| [PKU-YuanGroup / AI4S-Figure](https://github.com/PKU-YuanGroup/AI4S-Figure/blob/2043591b57b01f4152ef49b3f3f2123078bb7807/SKILL.md) | 2026-12-23 | 22 | 核对数据语义、聚合影响和原有图形配置，保留分析脚本 |
| [DELONG-L / paper-figures-tables](https://github.com/DELONG-L/Academic-Paper-Skills/blob/827e13e2299c0a15d397ce095bc548817a2cf3cb/paper-figures-tables/SKILL.md) | 2026-10-17 | 14 | 按用途选图或表，以最终栏宽检查标签和分组 |
| [Orchestra-Research / academic-plotting](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/773a52944ba4747a18bd4ae9ade53fff041adcbc/20-ml-paper-writing/academic-plotting/SKILL.md) | 2026-06-16 | 15,514 | 先区分示意图和数据图，再检查图例与布局 |

## 原生输出优先

不沿用强制选择 Python 或 R、另描 SVG、生成式重画实测图、用模板造数据、固定输出 JPG、默认启动多人审稿或自动投稿等做法。原软件的直接输出优先，详见[版式与来源](layout.md)。

早期语言规则来自本项目，工程图表和导出流程承接 [2.0.1](https://github.com/tsuntungngaing-jtn/academic-scrub/tree/v2.0.1) 与 [engineering-research-skill](https://github.com/tsuntungngaing-jtn/engineering-research-skill/tree/27d6691c50bbec509f1b1446489577eb07784476) 的 MIT 许可资料。
