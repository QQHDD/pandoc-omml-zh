# pandoc-omml-zh 示例模板
# 用这个 .md 文件 + pandoc --mathml + fix_patent_format.py 生成 Word 文档

## 示例1: 归一化拓扑熵

施工道路网络的拓扑熵反映工作面在道路上的分布均衡程度：

$$\hat{H}_{\text{road}} = -\sum_{i=1}^{N-1}\frac{d_i}{2E}\cdot\ln\frac{d_i}{2E}/\ln(N-1)$$

其中 $i$ 为施工道路编号，$N$ 为施工道路总数，$d_i$ 为第 $i$ 条道路上同时施工的工作面数量，$E$ 为施工区域总数。

## 示例2: 活动熵

不同类型施工活动工程量的均衡程度：

$$\hat{H}_{\text{act}} = -\sum_{j=1}^{M}\frac{A_j}{A_{\text{total}}}\cdot\ln\frac{A_j}{A_{\text{total}}}/\ln(M)$$

## 示例3: 空间耦合熵

工作面之间的相互影响与空间关联强度：

$$Z = \sum_{i<j}\exp\!\left(-\frac{d_{ij}}{D_0}\right)$$

$$\hat{H}_{\text{coup}} = -\sum_{i<j}\frac{\exp\!\left(-\frac{d_{ij}}{D_0}\right)}{Z}\cdot\ln\frac{\exp\!\left(-\frac{d_{ij}}{D_0}\right)}{Z}/\ln\frac{N(N-1)}{2}$$

## 示例4: 综合熵

$$\hat{H}_{\text{CIE}} = \alpha\cdot\hat{H}_{\text{road}} + \beta\cdot\hat{H}_{\text{act}} + \gamma\cdot\hat{H}_{\text{coup}}$$

其中 $\alpha + \beta + \gamma = 1$。

## 示例5: 基本数学公式

- 分数：$\frac{a}{b}$
- 求和：$\sum_{i=1}^{n} x_i$
- 积分：$\int_{a}^{b} f(x) dx$
- 极限：$\lim_{x \to \infty} f(x)$
- 矩阵：$\begin{bmatrix} a & b \\ c & d \end{bmatrix}$
- 希腊字母：$\alpha, \beta, \gamma, \delta, \theta, \mu, \sigma, \omega$
- 函数名：$\ln(x), \exp(x), \sin(x), \cos(x), \log(x)$
- 上标下标：$x^2, x_{ij}, e^{i\theta}$
- 根式：$\sqrt{x}, \sqrt[3]{x}$
- 矢量：$\vec{v}, \hat{a}$

## 生成命令

```bash
# Step 1: pandoc 转换 (生成含 OMML 公式的 DOCX)
pandoc patent_template.md -o output.docx --mathml

# Step 2: 中文格式处理 (宋体、A4、页脚页码)
python fix_patent_format.py output.docx output_final.docx

# 或者一步到位:
python generate_patent_pandoc.py patent_template.md my_patent.docx
```
