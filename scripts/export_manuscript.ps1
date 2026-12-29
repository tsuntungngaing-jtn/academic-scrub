<#
.SYNOPSIS
  Markdown → LaTeX (XeLaTeX/ctexart) → PDF + Word (.docx)

.PARAMETER InputMarkdown
  Path to CASE_STUDY.md or similar narrative.

.PARAMETER OutDir
  New output directory.

.PARAMETER Title
  Optional PDF/DOCX title metadata.
#>
param(
  [Parameter(Mandatory = $true)][string]$InputMarkdown,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [string]$Title = "",
  [string]$MainFont = "SimSun",
  [switch]$AllowDocxWithoutPdf
)

$ErrorActionPreference = "Stop"
function Log([string]$m) { Write-Host $m; Add-Content -Path $script:LogFile -Value $m -Encoding UTF8 }

$InputMarkdown = (Resolve-Path -LiteralPath $InputMarkdown).Path
$mdDir = Split-Path $InputMarkdown -Parent
$stem = [IO.Path]::GetFileNameWithoutExtension($InputMarkdown)
if (Test-Path -LiteralPath $OutDir) { throw "Choose a new output directory to avoid mixing previous exports." }
New-Item -ItemType Directory -Path $OutDir | Out-Null
$OutDir = (Resolve-Path -LiteralPath $OutDir).Path
$script:LogFile = Join-Path $OutDir "EXPORT_LOG.md"
$build = Join-Path $OutDir "build"
New-Item -ItemType Directory -Force -Path $build | Out-Null

$pandocCmd = Get-Command pandoc -ErrorAction SilentlyContinue
$xelatexCmd = Get-Command xelatex -ErrorAction SilentlyContinue
if (-not $pandocCmd) { throw "pandoc not found on PATH" }
if (-not $xelatexCmd -and -not $AllowDocxWithoutPdf) { throw "xelatex not found on PATH (install MiKTeX/TeX Live)" }
$pandoc = $pandocCmd.Source
$xelatex = $xelatexCmd.Source

@"
# Manuscript export log

- Input: ``$InputMarkdown``
- OutDir: ``$OutDir``
- Started: $(Get-Date -Format o)
- Pandoc: $(& $pandoc --version | Select-Object -First 1)
- XeLaTeX: $xelatex
- MainFont: $MainFont

"@ | Set-Content -Path $script:LogFile -Encoding UTF8

$texPath = Join-Path $build "$stem.tex"
$pdfPath = Join-Path $build "$stem.pdf"
$docxPath = Join-Path $OutDir "$stem.docx"
$mediaDir = Join-Path $build "media"

$resourcePath = @($mdDir, (Join-Path $mdDir "figures"), (Join-Path $mdDir "literature_pack")) -join [IO.Path]::PathSeparator

$pandocToTex = @(
  $InputMarkdown,
  "-f", "markdown",
  "-t", "latex",
  "-s",
  "-o", $texPath,
  "--resource-path=$resourcePath",
  "--extract-media=$mediaDir",
  "-V", "documentclass=ctexart",
  "-V", "geometry:margin=2.5cm",
  "-V", "CJKmainfont=$MainFont",
  "--shift-heading-level-by=0"
)
if ($Title) { $pandocToTex += @("-M", "title=$Title") }

Log "### Step 1: Pandoc → LaTeX"
Log ("Command: pandoc " + ($pandocToTex -join ' '))
& $pandoc @pandocToTex
if ($LASTEXITCODE -ne 0) { throw "Pandoc MD→TeX failed: $LASTEXITCODE" }
Log "OK tex=$texPath"

# Ensure ctex + xeCJK friendly engine note in tex if pandoc omitted
$texText = Get-Content $texPath -Raw -Encoding UTF8
if ($texText -notmatch "ctex") {
  Log "WARN: documentclass may not be ctexart; check preamble"
}

Log "### Step 2: XeLaTeX → PDF"
$xe1 = $null
$xe2 = $null
if ($xelatexCmd) {
  Push-Location $build
  try {
    & $xelatex -interaction=nonstopmode -halt-on-error "$stem.tex" 2>&1 | Tee-Object -FilePath (Join-Path $build "xelatex_pass1.log") | Out-Null
    $xe1 = $LASTEXITCODE
    Log "XeLaTeX pass1 exit=$xe1"
    if ($xe1 -eq 0) {
      & $xelatex -interaction=nonstopmode -halt-on-error "$stem.tex" 2>&1 | Tee-Object -FilePath (Join-Path $build "xelatex_pass2.log") | Out-Null
      $xe2 = $LASTEXITCODE
      Log "XeLaTeX pass2 exit=$xe2"
    }
  } finally {
    Pop-Location
  }
} else { Log "XeLaTeX not available, explicit DOCX-only fallback." }
$pdfOk = ($xe1 -eq 0 -and $xe2 -eq 0 -and (Test-Path -LiteralPath $pdfPath -PathType Leaf) -and (Get-Item -LiteralPath $pdfPath).Length -gt 0)
Log "PDF usable=$pdfOk path=$pdfPath"
if (-not $pdfOk -and -not $AllowDocxWithoutPdf) {
  throw "XeLaTeX did not produce PDF. See build/xelatex_pass1.log. Word export blocked (LaTeX required)."
}

Log "### Step 3: Pandoc LaTeX/MD → DOCX"
# Prefer tex→docx when PDF succeeded; else optional degraded md→docx
$docxSrc = if ($pdfOk -and (Test-Path $texPath)) { $texPath } else { $InputMarkdown }
$docxArgs = @(
  $docxSrc,
  "-t", "docx",
  "-o", $docxPath,
  ("--resource-path=" + (@($resourcePath, $mediaDir, $build) -join [IO.Path]::PathSeparator)),
  "--extract-media=$(Join-Path $OutDir 'docx_media')"
)
Log ("Command: pandoc " + ($docxArgs -join ' '))
& $pandoc @docxArgs
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $docxPath -PathType Leaf) -or (Get-Item -LiteralPath $docxPath).Length -eq 0) { throw "Pandoc → DOCX failed: $LASTEXITCODE" }

# Copy PDF next to docx for handoff
if ($pdfOk) {
  Copy-Item -Force $pdfPath (Join-Path $OutDir "$stem.pdf")
}

Log ""
Log "## Result"
Log "- DOCX: ``$docxPath``"
if ($pdfOk) { Log "- PDF:  ``$(Join-Path $OutDir "$stem.pdf")``" } else { Log "- PDF: not delivered" }
Log "- TEX:  ``$texPath``"
Log "- Finished: $(Get-Date -Format o)"
Log ""
Log "Scientific content was not rewritten by this export."

Write-Host "EXPORT_OK docx=$docxPath"
