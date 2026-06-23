"""generate_patent_pandoc.py — Full pipeline: markdown + LaTeX → pandoc --mathml → Chinese-formatted DOCX

Usage:
  python generate_patent_pandoc.py                          # Use built-in patent template
  python generate_patent_pandoc.py mydoc.md                 # Custom markdown
  python generate_patent_pandoc.py mydoc.md mydoc.docx      # Custom input & output
"""

import os, sys, subprocess, tempfile, shutil

# Try to find pandoc automatically
PANDOC_CANDIDATES = [
    "pandoc",
    r"C:\Users\86156\AppData\Local\Microsoft\WinGet\Packages\JohnMacFarlane.Pandoc_Microsoft.Winget.Source_8wekyb3d8bbwe\pandoc-3.10\pandoc.exe",
    r"C:\Program Files\Pandoc\pandoc.exe",
]
try:
    PANDOC = os.environ.get("PANDOC_PATH", "")
    if not PANDOC:
        for c in PANDOC_CANDIDATES:
            try:
                subprocess.run([c, "--version"], capture_output=True, check=True)
                PANDOC = c
                break
            except (FileNotFoundError, subprocess.CalledProcessError):
                continue
    if not PANDOC:
        PANDOC = "pandoc"  # hope it's on PATH
except Exception:
    PANDOC = "pandoc"

FIX_SCRIPT = os.path.join(os.path.dirname(__file__), "fix_patent_format.py")

# Built-in patent template
BUILTIN_TEMPLATE = r"""---
title: "发明专利-一种基于施工界面熵的方法"
---

# 说 明 书 摘 要

本发明公开了一种基于施工界面熵（Construction Interface Entropy, CIE）的土石方工程组织复杂性量化评估与预警方法。定义了归一化拓扑熵 $\hat{H}_{\text{road}}$、归一化活动熵 $\hat{H}_{\text{act}}$ 和归一化空间耦合熵 $\hat{H}_{\text{coup}}$，通过加权组合得到施工界面熵 $\hat{H}_{\text{CIE}}$，并确定临界阈值 $H_{\text{critical}}$，实现施工系统混沌状态的分级预警。

# 权 利 要 求 书

1、一种基于施工界面熵的土石方工程组织复杂性量化评估与预警方法，其特征在于包括以下步骤：步骤一，建立施工系统的数据模型；步骤二，计算 $\hat{H}_{\text{road}}$、$\hat{H}_{\text{act}}$、$\hat{H}_{\text{coup}}$；步骤三，加权求和得 $H_{\text{CIE}}$；步骤四，确定 $H_{\text{critical}}$；步骤五，分级预警。

2、根据权利要求1所述的方法，其特征在于，步骤二中归一化拓扑熵的计算公式为：

$$\hat{H}_{\text{road}} = -\sum_{i=1}^{N-1}\frac{d_i}{2E}\cdot\ln\frac{d_i}{2E}/\ln(N-1)$$

3、根据权利要求1所述的方法，其特征在于，步骤二中归一化活动熵的计算公式为：

$$\hat{H}_{\text{act}} = -\sum_{j=1}^{M}\frac{A_j}{A_{\text{total}}}\cdot\ln\frac{A_j}{A_{\text{total}}}/\ln(M)$$

4、根据权利要求1所述的方法，其特征在于，步骤二中归一化空间耦合熵的计算公式为：

$$Z = \sum_{i<j}\exp\!\left(-\frac{d_{ij}}{D_0}\right)$$

$$\hat{H}_{\text{coup}} = -\sum_{i<j}\frac{\exp\!\left(-\frac{d_{ij}}{D_0}\right)}{Z}\cdot\ln\frac{\exp\!\left(-\frac{d_{ij}}{D_0}\right)}{Z}/\ln\frac{N(N-1)}{2}$$

5、根据权利要求1所述的方法，其特征在于，步骤三中施工界面熵的计算公式为：

$$\hat{H}_{\text{CIE}} = \alpha\cdot\hat{H}_{\text{road}} + \beta\cdot\hat{H}_{\text{act}} + \gamma\cdot\hat{H}_{\text{coup}}$$

其中 $\alpha$、$\beta$、$\gamma$ 为权重系数，$\alpha+\beta+\gamma=1$。

# 技 术 领 域

本发明属于水利水电工程及岩土工程施工技术领域，具体涉及一种基于施工界面熵（CIE）的土石方工程组织复杂性量化评估与预警方法。

# 背 景 技 术

在大型土石方工程中，施工系统的组织复杂性直接影响工程进度、资源利用效率和安全风险。传统施工组织设计主要依赖工程师经验，缺乏对施工系统整体复杂性的定量描述。

# 发 明 内 容

本发明从信息熵理论出发，将施工系统视为一个复杂信息交互系统，从拓扑熵、活动熵和空间耦合熵三个维度刻画其组织复杂性。通过加权组合得到施工界面熵（CIE），并基于临界阈值实现分级预警。

# 具 体 实 施 方 式

以某大型水电工程坝肩开挖项目为例，根据公式计算 $\hat{H}_{\text{road}}$、$\hat{H}_{\text{act}}$ 和 $\hat{H}_{\text{coup}}$，确定权重系数 $\alpha = 0.3$、$\beta = 0.3$、$\gamma = 0.4$，计算施工界面熵 $\hat{H}_{\text{CIE}}$，并根据临界阈值 $H_{\text{critical}} = 0.65$ 进行分级预警。
"""


def pandoc_available():
    """Check if pandoc is installed and working."""
    try:
        r = subprocess.run([PANDOC, "--version"], capture_output=True, text=True, timeout=5)
        if r.returncode == 0:
            version = r.stdout.splitlines()[0] if r.stdout else "unknown"
            print(f"pandoc found: {version}")
            return True
    except Exception:
        pass
    print("WARNING: pandoc not found. Install from https://pandoc.org/installing.html")
    print(f"  Tried: {PANDOC}")
    return False


def generate(input_path=None, output_path=None):
    """Generate a Chinese-formatted DOCX from markdown + LaTeX.
    
    Args:
        input_path: Path to markdown file, or None for built-in patent template
        output_path: Output DOCX path, or None for auto-naming
    
    Returns:
        True on success, False on failure
    """
    if not pandoc_available():
        return False
    
    # Prepare paths
    tmp_md = os.path.join(tempfile.gettempdir(), "pandoc_omml_input.md")
    tmp_docx = os.path.join(tempfile.gettempdir(), "pandoc_omml_temp.docx")
    
    if input_path:
        # Use user's markdown
        shutil.copy2(input_path, tmp_md)
    else:
        # Use built-in template
        with open(tmp_md, "w", encoding="utf-8") as f:
            f.write(BUILTIN_TEMPLATE)
        print("Using built-in patent template")
    
    if not output_path:
        input_name = os.path.splitext(os.path.basename(input_path or "patent"))[0]
        output_path = f"{input_name}_formatted.docx"
    
    # Run pandoc
    print("Converting markdown + LaTeX → DOCX (OMML)...")
    r = subprocess.run(
        [PANDOC, tmp_md, "-o", tmp_docx, "--mathml"],
        capture_output=True, text=True
    )
    if r.returncode != 0:
        print(f"PANDOC ERROR:\n{r.stderr}")
        return False
    print(f"  pandoc OK: {os.path.getsize(tmp_docx)} bytes")
    
    # Post-process
    print("Applying Chinese formatting...")
    r2 = subprocess.run(
        [sys.executable, FIX_SCRIPT, tmp_docx, output_path],
        capture_output=True, text=True
    )
    if r2.returncode != 0:
        print(f"FIX ERROR:\n{r2.stderr}")
        return False
    print(f"  {r2.stdout.strip()}")
    
    # Cleanup
    os.remove(tmp_md)
    os.remove(tmp_docx)
    
    print(f"\n[OK] Done: {output_path}")
    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Markdown + LaTeX → Chinese-formatted Word DOCX")
    parser.add_argument("input", nargs="?", default=None, help="Markdown input file (omit for built-in template)")
    parser.add_argument("output", nargs="?", default=None, help="DOCX output file")
    args = parser.parse_args()
    
    success = generate(args.input, args.output)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
