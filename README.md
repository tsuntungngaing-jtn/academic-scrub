# academic-scrub 2.0.1

中英文学术写作与工程研究技能，适用于 Codex 和 Cursor。整合 [engineering-research-skill](https://github.com/tsuntungngaing-jtn/engineering-research-skill) 的工程模块。默认交付成稿，只有明确要求审计时才附审校记录。

**原软件能直接出图、出表，就在原软件内完成。** 可以用 API 批量操作原软件。禁止为了统一样式导出数据再重画。优先在源项目内调整字体、图例和色标，保留可编辑对象。

## 安装和试用

将此版本安装到空目录。已有安装请先备份，避免覆盖本地修改。

```bash
git clone --branch v2.0.1 --depth 1 https://github.com/tsuntungngaing-jtn/academic-scrub.git ~/.codex/skills/academic-scrub
```

Cursor 使用 ~/.cursor/skills/academic-scrub。新会话示例：

> $academic-scrub 清理摘要中的作业要求和防御性措辞，保留实验条件、负结果和原始引文。检查图表标题与正文单位是否一致。

## 使用指南

| 任务 | 入口 |
|---|---|
| 语言与证据 | [语义终审](editorial-pass.md) · [改写示例](examples.md) |
| 表格、原生图片和排版 | [图表与版式](layout.md) · [工程图表](engineering/skills/scientific-figure/guide.md) |
| 工程研究 | [12 个内部模块](engineering/guide.md) |

在安装目录执行 `python scripts/check.py draft.docx`。只读扫描支持 TXT、Markdown、TeX、CSV、DOCX、PPTX 和 SVG。命中项需要结合语境判断，作业调度和家庭作业研究等用法应保留。脚本不能代替对嵌图和实际页面的目视检查。

工程目录原项目的历史安装说明仅供追溯，本版本只需安装一次，以[根入口](SKILL.md)为准。论文复刻沿用项目约定的求解与验收规则。

## 参考与许可

参考 [ai-paper-writing](https://github.com/GitZH-Chen/AI-Research-Skills)、[Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills)、[AI4S-Figure](https://github.com/PKU-YuanGroup/AI4S-Figure) 和 [Humanizer](https://github.com/blader/humanizer) 的方法。无须安装这些第三方技能。

[MIT](LICENSE) · [工程模块许可](engineering/LICENSE)
