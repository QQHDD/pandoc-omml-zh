"""fix_patent_format.py — Post-process pandoc DOCX for Chinese document formatting

Usage:
  python fix_patent_format.py input.docx                     # in-place
  python fix_patent_format.py input.docx output.docx         # copy
  python fix_patent_format.py input.docx output.docx --config custom_config.json

What it does:
  - Sets Chinese fonts (宋体 body, 黑体 title, 楷体 headings, Times New Roman for math)
  - Sets A4 page size with proper margins (1in top/bottom, 1.25in left/right)
  - Adds centered page number footer
  - Registers Chinese fonts in the font table
  - Preserves all OMML formulas from pandoc --mathml

Works with ANY pandoc --mathml generated DOCX, not just patents.
"""

import zipfile, os, sys, json, tempfile
from lxml import etree

# Default style configuration for Chinese patents
DEFAULT_STYLES = {
    "Normal":         {"ea": "宋体", "as": "Times New Roman", "sz": 24, "b": False},
    "BodyText":       {"ea": "宋体", "as": "Times New Roman", "sz": 24, "b": False},
    "FirstParagraph": {"ea": "宋体", "as": "Times New Roman", "sz": 24, "b": False},
    "Title":          {"ea": "黑体", "as": "Times New Roman", "sz": 44, "b": True},
    "Subtitle":       {"ea": "黑体", "as": "Times New Roman", "sz": 36, "b": True},
    "Heading1":       {"ea": "楷体", "as": "Times New Roman", "sz": 28, "b": True},
    "Heading2":       {"ea": "楷体", "as": "Times New Roman", "sz": 26, "b": True},
    "Heading3":       {"ea": "楷体", "as": "Times New Roman", "sz": 24, "b": True},
}

# Default page setup (twips)
DEFAULT_PAGE = {
    "w": "11906",    # A4 width
    "h": "16838",    # A4 height
    "top": "1440",   # 1 inch
    "bottom": "1440",
    "left": "1800",  # 1.25 inch
    "right": "1800",
    "header": "720",
    "footer": "720",
}

def _ns(prefix, tag=None):
    """Return Clark notation for a namespace-prefixed tag or full URI."""
    NSMAP = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    if tag:
        return "{%s}%s" % (NSMAP[prefix], tag)
    return NSMAP[prefix]

def w(tag):
    return "{%s}%s" % (_ns("w"), tag)

def r(tag):
    return "{%s}%s" % (_ns("r"), tag)

def fix_patent_format(input_path, output_path, styles=None, page=None, font_names=None):
    """Post-process a pandoc --mathml generated DOCX.
    
    Args:
        input_path: Path to pandoc-generated DOCX
        output_path: Output path
        styles: Dict of {style_id: {"ea": str, "as": str, "sz": int, "b": bool}}
        page: Dict of page settings
        font_names: List of Chinese font names to register in font table
    
    Returns:
        File size in bytes
    """
    if styles is None:
        styles = DEFAULT_STYLES
    if page is None:
        page = DEFAULT_PAGE
    if font_names is None:
        font_names = ["宋体", "黑体", "楷体"]
    
    # Read input DOCX
    with zipfile.ZipFile(input_path, "r") as zin:
        files = {n: zin.read(n) for n in zin.namelist()}
    
    # === 1. Styles ===
    style_root = etree.fromstring(files["word/styles.xml"])
    for style in style_root.findall(w("style")):
        sid = style.get(w("styleId"))
        if sid not in styles:
            continue
        cfg = styles[sid]
        rPr = style.find(w("rPr"))
        if rPr is None:
            rPr = etree.SubElement(style, w("rPr"))
        for tag in ["rFonts", "sz", "szCs", "b"]:
            el = rPr.find(w(tag))
            if el is not None:
                rPr.remove(el)
        rf = etree.SubElement(rPr, w("rFonts"))
        rf.set(w("eastAsia"), cfg["ea"])
        rf.set(w("ascii"), cfg["as"])
        rf.set(w("hAnsi"), cfg["as"])
        sz = etree.SubElement(rPr, w("sz"))
        sz.set(w("val"), str(cfg["sz"]))
        sc = etree.SubElement(rPr, w("szCs"))
        sc.set(w("val"), str(cfg["sz"]))
        if cfg["b"]:
            etree.SubElement(rPr, w("b"))
    files["word/styles.xml"] = etree.tostring(style_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # === 2. Document (sectPr) ===
    doc_root = etree.fromstring(files["word/document.xml"])
    body = doc_root.find(w("body"))
    sectPr = body.find(w("sectPr"))
    if sectPr is None:
        sectPr = etree.SubElement(body, w("sectPr"))
    
    # Page size
    pgSz = sectPr.find(w("pgSz"))
    if pgSz is None:
        pgSz = etree.Element(w("pgSz"))
        sectPr.insert(0, pgSz)
    pgSz.set(w("w"), page["w"])
    pgSz.set(w("h"), page["h"])
    
    # Margins
    pgMar = sectPr.find(w("pgMar"))
    if pgMar is None:
        pgMar = etree.Element(w("pgMar"))
        idx = list(sectPr).index(pgSz) + 1 if pgSz in sectPr else 0
        sectPr.insert(idx, pgMar)
    for key in ["top", "bottom", "left", "right", "header", "footer"]:
        if key in page:
            pgMar.set(w(key), page[key])
    
    # Footer reference
    fr = sectPr.find(w("footerReference"))
    if fr is None:
        fr = etree.Element(w("footerReference"))
        sectPr.insert(0, fr)
    fr.set(w("type"), "default")
    fr.set(r("id"), "rFooter1")
    
    files["word/document.xml"] = etree.tostring(doc_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # === 3. Footer (PAGE field) ===
    ftr = etree.Element(w("ftr"), nsmap={"w": _ns("w"), "r": _ns("r")})
    fp = etree.SubElement(ftr, w("p"))
    pPr = etree.SubElement(fp, w("pPr"))
    etree.SubElement(pPr, w("jc")).set(w("val"), "center")
    
    def add_footer_run(parent, fld_type=None, instr=None):
        r_elem = etree.SubElement(parent, w("r"))
        rp = etree.SubElement(r_elem, w("rPr"))
        rfonts = etree.SubElement(rp, w("rFonts"))
        rfonts.set(w("eastAsia"), "宋体")
        rfonts.set(w("ascii"), "Times New Roman")
        rfonts.set(w("hAnsi"), "Times New Roman")
        etree.SubElement(rp, w("sz")).set(w("val"), "20")
        etree.SubElement(rp, w("szCs")).set(w("val"), "20")
        if fld_type:
            etree.SubElement(r_elem, w("fldChar")).set(w("fldCharType"), fld_type)
        if instr:
            it = etree.SubElement(r_elem, w("instrText"))
            it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            it.text = instr
    
    add_footer_run(fp, fld_type="begin")
    add_footer_run(fp, instr=" PAGE ")
    add_footer_run(fp, fld_type="end")
    files["word/footer1.xml"] = etree.tostring(ftr, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # === 4. Content Types ===
    ct_root = etree.fromstring(files["[Content_Types].xml"])
    CTN = "http://schemas.openxmlformats.org/package/2006/content-types"
    if not any(ch.get("PartName") == "/word/footer1.xml" for ch in ct_root):
        ov = etree.SubElement(ct_root, "{%s}Override" % CTN)
        ov.set("PartName", "/word/footer1.xml")
        ov.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml")
    files["[Content_Types].xml"] = etree.tostring(ct_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # === 5. Document Relationships ===
    rels_root = etree.fromstring(files["word/_rels/document.xml.rels"])
    RNS = "http://schemas.openxmlformats.org/package/2006/relationships"
    if not any(ch.get("Target") == "footer1.xml" for ch in rels_root):
        re = etree.SubElement(rels_root, "{%s}Relationship" % RNS)
        re.set("Id", "rFooter1")
        re.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer")
        re.set("Target", "footer1.xml")
    files["word/_rels/document.xml.rels"] = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # === 6. Font Table ===
    ft_root = etree.fromstring(files["word/fontTable.xml"])
    existing = {f.get(w("name")) for f in ft_root.findall(w("font"))}
    for fn in font_names:
        if fn not in existing:
            nf = etree.SubElement(ft_root, w("font"))
            nf.set(w("name"), fn)
            etree.SubElement(nf, w("altName")).set(w("val"), fn)
    files["word/fontTable.xml"] = etree.tostring(ft_root, xml_declaration=True, encoding="UTF-8", standalone=True)
    
    # Write output
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in files.items():
            zout.writestr(name, data)
    
    return os.path.getsize(output_path)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else input_path
    
    # Parse optional --config
    config = {}
    for i, arg in enumerate(sys.argv):
        if arg == "--config" and i + 1 < len(sys.argv):
            with open(sys.argv[i + 1], "r", encoding="utf-8") as f:
                config = json.load(f)
    
    styles = config.get("styles", DEFAULT_STYLES)
    page = config.get("page", DEFAULT_PAGE)
    font_names = config.get("font_names", ["宋体", "黑体", "楷体"])
    
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found")
        sys.exit(1)
    
    sz = fix_patent_format(input_path, output_path, styles, page, font_names)
    print(f"Fixed: {sz} bytes -> {output_path}")


if __name__ == "__main__":
    main()
