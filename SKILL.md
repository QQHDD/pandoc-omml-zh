---
name: pandoc-omml-zh
description: >-
  Write Word documents with LaTeX math formulas, convert to native Word OMML.
  Supports Chinese patent formatting (宋体/黑体/楷体, A4, page numbers).
  One-command pipeline: markdown + LaTeX → pandoc --mathml → Chinese-formatted DOCX.
---

# pandoc-omml-zh Skill

## Prerequisites

- **Pandoc 3.x** must be installed and on PATH, or configured via `PANDOC_PATH` env var
- **Python 3.8+** with `lxml`
- Chinese fonts (宋体, 黑体, 楷体) — pre-installed on Chinese Windows

## Installation

```bash
pip install lxml
```

Set pandoc path if not on PATH:

```powershell
# PowerShell
$env:PANDOC_PATH = "C:\path\to\pandoc.exe"

# Or permanently:
[System.Environment]::SetEnvironmentVariable("PANDOC_PATH", "C:\path\to\pandoc.exe", "User")
```

## Usage

### Quick: Markdown → Word with formulas

```bash
pandoc input.md -o output.docx --mathml
python fix_patent_format.py output.docx output_final.docx
```

### Full: Generate Chinese patent document

```bash
python generate_patent_pandoc.py my_patent.docx
```

### Validate output

```bash
python validate_docx.py output.docx
```

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/fix_patent_format.py` | Post-process pandoc DOCX: Chinese fonts, A4, margins, PAGE footer |
| `scripts/generate_patent_pandoc.py` | Full pipeline: built-in patent template → pandoc → post-process |
| `scripts/validate_docx.py` | Validate: OMML formulas, fonts, page setup, footer, ZIP integrity |

## How It Works

`pandoc --mathml` converts LaTeX math to MathML, embedded in DOCX as native OMML
(Office Math Markup Language). The fix script modifies the DOCX ZIP at the XML level
to apply Chinese formatting standards.
