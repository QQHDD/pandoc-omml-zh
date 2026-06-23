# pandoc-omml-zh

**AI 写文档，公式在 Word 里崩了？这个工具救你。**

ChatGPT / Claude / DeepSeek 生成的 Markdown + LaTeX，转成 Word 之后公式全变方框、乱码、格式稀碎——因为 Word 不认识 LaTeX。

**一行命令，把 LaTeX 公式变成 Word 原生可编辑的 OMML 公式对象。**

```bash
pandoc 你的文档.md -o 你的文档.docx --mathml
```

---

## 场景

你让 AI 帮你写了一份东西，里面有数学公式：

```markdown
## 熵权法

第 $i$ 个指标的熵值为：

$$e_i = -\frac{1}{\ln n}\sum_{j=1}^{n} p_{ij} \ln p_{ij}$$
```

你把这段扔进 Word → 公式变成 **□□** 或者乱码 → 心态崩了。

**用这个工具：** 保持原样 .md 文件，一行命令，出来的 Word 里公式是原生可编辑的。

---

## 安装

```bash
# 1. Python 包
pip install lxml

# 2. Pandoc（公式转 OMML 的核心引擎）
# Windows: winget install JohnMacfarlane.Pandoc
# macOS:   brew install pandoc
# Linux:   apt install pandoc

# 验证
pandoc --version  # 需要 3.x 版本
```

## 使用

```bash
# AI 生成的文档，假设叫 report.md
pandoc report.md -o report.docx --mathml
```

打开 `report.docx`，所有公式都是 Word 里可以双击编辑的——不是截图、不是 MathType、不乱码。

### 更多例子

```bash
# 用内置模板测试
# 用内置模板测试（含中文格式演示）
`ash
python scripts/generate.py

# 中文格式修复（字体、页边距、页脚）
python scripts/fix_format.py report.docx report_final.docx

# 验证输出
python scripts/validate_docx.py report.docx
```

---

## 原理

```
LaTeX公式  →  pandoc --mathml  →  MathML  →  Word解析为OMML对象
```

pandoc 不做公式截图或嵌入图片，它把 LaTeX 转成标准的 MathML，Word 读到 MathML 自动渲染为原生公式对象（OMML）。双击就能编辑，跟手动插入的公式一模一样。

`fix_format.py` 额外做了：宋体/黑体/楷体字体设定、A4 纸张、页脚页码——这些 pandoc 不管。

---

## 目录结构

```
scripts/
  fix_format.py       # 中文格式后处理
  generate.py  # 一键生成（内置模板）
  validate_docx.py           # DOCX 验证工具
examples/
  公式示例模板.md         # 示例模板
```

## 依赖

- Python 3.8+ + lxml
- Pandoc 3.x
- 中文字体（宋体、黑体、楷体）— Windows 中文版自带
