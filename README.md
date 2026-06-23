# pandoc-omml-zh

把 LaTeX 数学公式变成 **Word 原生可编辑的公式**（OMML），不是图片，不是 MathType，不崩不乱码。

---

## 痛点

写技术文档、论文、专利，公式是绕不开的坑：

| 方式 | 问题 |
|------|------|
| 截图 | 不可编辑、不可搜索、缩放糊 |
| MathType | 要钱、老掉牙、兼容性玄学 |
| Word自带公式编辑器 | 手动点按、慢、复杂公式崩溃 |
| LaTeX → 复制到Word | 经常变方框、变乱码 |

## 方案

```
Markdown + LaTeX公式  →  pandoc --mathml  →  Word原生OMML公式(.docx)
```

pandoc 把 LaTeX 转成 MathML，Word 原生渲染为 OMML 公式对象——可双击编辑、可搜索、可缩放、不依赖任何插件。

## 快速开始

### 安装

```bash
# Python + lxml
pip install lxml

# Pandoc 3.x
# Windows: winget install JohnMacfarlane.Pandoc
# macOS:   brew install pandoc
# Linux:   apt install pandoc
```

### 写个文档

建一个 `demo.md`：

```markdown
# 公式测试

熵的定义：

$$H(X) = -\sum_{i=1}^{n} p(x_i) \ln p(x_i)$$

归一化形式：

$$\hat{H} = H / \ln(n)$$

混合使用行内公式 $E = mc^2$ 和行间公式。

正态分布：

$$f(x) = \frac{1}{\sigma\sqrt{2\pi}} \exp\!\left(-\frac{(x-\mu)^2}{2\sigma^2}\right)$$
```

### 生成Word文档

```bash
pandoc demo.md -o demo.docx --mathml
```

打开 `demo.docx`，所有公式都是 **Word原生可编辑的**。

## 中文专利格式（附加）

pandoc 只处理公式转 OMML，不处理字体、页边距、页脚。`fix_patent_format.py` 帮你补这个：

```bash
python fix_patent_format.py demo.docx patent.docx
```

它做了什么：
- 正文→宋体，标题→黑体，节标题→楷体，英文/数字→Times New Roman
- 纸张→A4，边距→上下1英寸、左右1.25英寸
- 页脚→居中页码
- 字体表→注册宋体/黑体/楷体

## 验证

```bash
python validate_docx.py patent.docx
# 输出公式数量、A4、页脚等信息
```

## 一键生成

```bash
python generate_patent_pandoc.py       # 内置专利模板
python generate_patent_pandoc.py my.md # 用自己的md
```

## 依赖

- Python 3.8+，lxml
- Pandoc 3.x（公式转OMML必需）
- 中文字体：宋体、黑体、楷体（Windows中文版自带）

## LICENSE

MIT
