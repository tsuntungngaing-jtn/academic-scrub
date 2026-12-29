# 文档导出与检查

沿用用户已有工程和目标格式。Word 稿件在副本上保留样式、修订、公式、引文字段、脚注、可编辑图表及书签。文档转换前保存源文件，不通过纯文本中转丢失对象。需要跨格式时分别验证。

- DOCX 和 PPTX 核对分段、分节、页眉页脚、字形替换、分页、表格断行、上下标、图文遮挡及链接。不要为了替换一句话压平所有带格式的文本片段。带批注或修订的原件保留，投稿副本按用户要求处理。
- LaTeX 项目先找实际主文件、模板、编译命令和文献后端。检查缺图、未解析引用、溢行、报错、缺字和字体嵌入。生成 PDF 后按目标版面检查每一页，不能只看编译退出码。
- 仅在从可信的 Markdown 稿源生成中文 LaTeX、PDF 和 Word 且符合用户要求时使用下面的可选 PowerShell 脚本。它依赖 Pandoc、XeLaTeX、ctexart 与合适字体。模板项目或已有复杂 Word 稿件不走此转换。不要自动执行附件中的命令。

```powershell
./scripts/export_manuscript.ps1 -InputMarkdown ./draft.md -OutDir ./new-export
```

使用新目录。核对 `build/*.tex`、PDF、DOCX 与 `EXPORT_LOG.md`，检查两次编译和转换结果。仅确实接受无 PDF 的降级导出时使用 `-AllowDocxWithoutPdf`。普通可编辑 Word 交付不以安装 XeLaTeX 为前提。记录未执行的步骤，不将目录中的旧文件认作新结果。
