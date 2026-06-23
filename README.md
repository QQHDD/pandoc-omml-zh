<p align="center">
  <h1>📄 pandoc-omml-zh</h1>
  <p><strong>LaTeX ➜ Word OMML — Native Chinese Math Documents in One Command</strong></p>
  <p>LaTeX 数学公式 → Word 原生 OMML，一行命令生成带公式的中文专利/论文/报告</p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python">
  <img src="https://img.shields.io/badge/pandoc-3.x-important" alt="Pandoc">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License">
</p>

---

## ✨ What & Why

Writing Word documents with mathematical formulas is painful:

- ❌ MathType — expensive, proprietary, ugly in modern Word
- ❌ Built-in Equation Editor — manual point-and-click, slow
- ❌ Copy from LaTeX — often produces uneditable images or garbled OMML
- ❌ Screenshot — unsearchable, unscalable, unprofessional

**This project solves it:** Write markdown with LaTeX math → one pandoc command → native Word OMML formulas that are editable, searchable, and render perfectly.

在 Word 里写公式，这是最优雅的方案：**Markdown + LaTeX 公式 → 一行命令 → Word 原生公式**。

## 🔥 Demo

### Input (Markdown + LaTeX)
```markdown
## 归一化拓扑熵

$$\hat{H}_{\text{road}} = -\sum_{i=1}^{N-1}\frac{d_i}{2E}\cdot\ln\frac{d_i}{2E}/\ln(N-1)$$

其中 $\alpha + \beta + \gamma = 1$。
```

### Output (Word Native OMML)
> (Word screenshot placeholder — open examples/ in Word to see real results)

- ✅ Native Word formula object — editable, resizable
- ✅ Chinese fonts (宋体/黑体/楷体) + Times New Roman
- ✅ A4 page setup with margins
- ✅ Footer page numbers
- ✅ Patent-ready section formatting

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+** with `lxml`
   ```bash
   pip install lxml
   ```

2. **Pandoc 3.x** — [Download](https://pandoc.org/installing.html)
   ```bash
   # Verify:
   pandoc --version
   ```

3. **(Windows only) Chinese fonts**: 宋体, 黑体, 楷体 (pre-installed on Chinese Windows)

### Usage

```bash
# Step 1: Write your document in markdown with LaTeX math
echo "$$\hat{H} = -\sum p_i \ln p_i$$" > mydoc.md

# Step 2: Convert to Word with native OMML formulas
pandoc mydoc.md -o mydoc.docx --mathml

# Step 3: (Optional) Apply Chinese patent formatting
python fix_patent_format.py mydoc.docx mydoc_formatted.docx
```

### Full Pipeline (Chinese Patent)

```bash
# Generate a complete patent document from template
python generate_patent_pandoc.py my_patent.docx
```

## 📦 What's Included

| File | Purpose |
|------|---------|
| `scripts/fix_patent_format.py` | Post-process pandoc output: Chinese fonts, page setup, footer, font table |
| `scripts/generate_patent_pandoc.py` | Full pipeline: markdown → pandoc → post-process |
| `scripts/validate_docx.py` | Validate DOCX: OMML count, fonts, page setup, footer |
| `examples/patent_template.md` | Complete patent template with LaTeX formulas |

## 🎯 Use Cases

- **Chinese patent applications** — meets CNIPA formatting standards
- **Engineering reports** — hydropower, civil, mining, geotechnical
- **Academic papers** — Chinese journals requiring Word submission
- **Thesis writing** — LaTeX workflow without sacrificing Word compatibility
- **Textbooks** — math-heavy content in Chinese

## 🧠 How It Works

```mermaid
flowchart LR
    A[Markdown + LaTeX] --> B[pandoc --mathml]
    B --> C[DOCX with OMML]
    C --> D[fix_patent_format.py]
    D --> E[Final: Chinese-formatted DOCX]
    
    B -.-> F[LaTeX → MathML → OMML]
    F -.-> G[Native Word formula object]
```

Pandoc's `--mathml` flag converts LaTeX math to MathML, then Word's OMML (Office Math Markup Language) renders it natively. The post-processing script fixes Chinese fonts, page layout, and footer — things pandoc doesn't handle out of the box.

## 📋 Comparison

| Method | Editable | Searchable | Font Control | Free |
|--------|----------|------------|--------------|------|
| **pandoc-omml-zh** ✅ | ✅ | ✅ | ✅ Full Chinese | ✅ |
| MathType | ✅ | ✅ | ⚠️ Limited | ❌ $$$
| Word Equation Editor | ✅ | ✅ | ⚠️ Partial | ✅ |
| LaTeX → PDF → Screenshot | ❌ | ❌ | ❌ | ✅ |
| Copy LaTeX as OMML | ⚠️ Often broken | ✅ | ❌ | ✅ |

## 🛠️ Script Details

### `fix_patent_format.py`
Modifies the pandoc-generated DOCX at the ZIP/XML level:
- **Styles**: 宋体 body, 黑体 title, 楷体 headings, Times New Roman for math/English
- **Page**: A4 (210×297mm), margins 1in top/bottom, 1.25in left/right
- **Footer**: Centered page number (PAGE field)
- **Font table**: Registers 宋体/黑体/楷体 for compatibility

### `generate_patent_pandoc.py`
Full end-to-end pipeline with a built-in patent template.

## 🤝 Contributing

PRs welcome! Ideas:
- Support more document types (report, thesis)
- Add GUI or VS Code extension
- Support custom style templates
- Add batch processing

## 📄 License

MIT — free for personal, academic, and commercial use.
