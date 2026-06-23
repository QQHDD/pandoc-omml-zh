---
name: pandoc-omml-zh
description: >-
  Fix AI-generated document formulas in Word. LaTeX -> native OMML.
  pandoc --mathml converts LaTeX formulas to editable Word formula objects.
  No more garbled formulas, no MathType, no screenshots.
---

# pandoc-omml-zh

AI generates markdown with LaTeX. Word doesn't understand LaTeX.
This tool bridges the gap: **pandoc --mathml** converts LaTeX math to
native Word OMML formula objects.

## Usage

```bash
pandoc input.md -o output.docx --mathml
python scripts/fix_format.py output.docx output_final.docx
python scripts/validate_docx.py output.docx
```

## Core Scripts

| Script | What it does |
|--------|-------------|
| `scripts/fix_format.py` | Apply Chinese fonts, A4 page, footer to pandoc output |
| `scripts/generate.py` | One-command pipeline with built-in template |
| `scripts/validate_docx.py` | Check formula count, page setup, fonts, footer |

## How It Works

`pandoc --mathml` converts LaTeX to MathML. Word reads MathML and renders
it as native OMML (Office Math Markup Language) — editable, searchable,
resolution-independent.
