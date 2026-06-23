"""validate_docx.py — Validate DOCX for OMML formulas, fonts, page setup, and footer.

Usage:
  python validate_docx.py document.docx
"""

import sys, zipfile, os
from xml.etree import ElementTree as ET
import re

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def qn(uri, tag):
    return "{%s}%s" % (uri, tag)


def count_xml(root, tag):
    """Count occurrences of a tag (can be any namespace)."""
    return len(root.findall(".//" + tag)) if isinstance(tag, str) else (
        len(root.findall(".//{%s}%s" % (tag[0], tag[1])))
    )


def validate(path):
    errors = []
    warnings = []
    
    filename = os.path.basename(path)
    
    try:
        z = zipfile.ZipFile(path, "r")
    except Exception as e:
        return {"errors": [f"Cannot open ZIP: {e}"], "warnings": [], "filename": filename}
    
    names = z.namelist()
    
    # Check core files
    for needed in ["word/document.xml", "[Content_Types].xml"]:
        if needed not in names:
            errors.append(f"Missing: {needed}")
    
    # Read document
    try:
        doc = ET.fromstring(z.read("word/document.xml"))
    except Exception as e:
        errors.append(f"Cannot parse word/document.xml: {e}")
        z.close()
        return {"errors": errors, "warnings": warnings, "filename": filename, "files": names}
    
    body = doc.find(qn(W, "body"))
    
    # Count OMML formulas
    omath_display = len(body.findall(".//" + qn(M, "oMathPara"))) if body is not None else 0
    omath_inline = len(body.findall(".//" + qn(M, "oMath"))) - omath_display
    omath_total = omath_display + omath_inline
    
    # Count superscript/subscript (vertAlign)
    vert_aligns = body.findall(".//" + qn(W, "vertAlign")) if body is not None else []
    sup_count = sum(1 for v in vert_aligns if v.get(qn(W, "val")) == "superscript")
    sub_count = sum(1 for v in vert_aligns if v.get(qn(W, "val")) == "subscript")
    
    # Check section properties
    sectPr = body.find(qn(W, "sectPr")) if body is not None else None
    a4 = False
    margins_ok = True
    if sectPr is not None:
        pgSz = sectPr.find(qn(W, "pgSz"))
        if pgSz is not None:
            w_val = pgSz.get(qn(W, "w"))
            h_val = pgSz.get(qn(W, "h"))
            a4 = (w_val == "11906" and h_val == "16838")
    
    # Check footer
    footer_refs = 0
    if sectPr is not None:
        footer_refs = len(sectPr.findall(qn(W, "footerReference")))
    
    # Check footer PAGE field
    page_fields = 0
    for fname in names:
        if fname.startswith("word/footer") and fname.endswith(".xml"):
            try:
                footer = ET.fromstring(z.read(fname))
                for instr in footer.findall(".//" + qn(W, "instrText")):
                    if instr.text and "PAGE" in instr.text:
                        page_fields += 1
            except Exception:
                pass
    
    # Check fonts used in styles
    try:
        styles = ET.fromstring(z.read("word/styles.xml"))
        fonts_used = set()
        for style in styles.findall(qn(W, "style")):
            rPr = style.find(qn(W, "rPr"))
            if rPr is not None:
                rFonts = rPr.find(qn(W, "rFonts"))
                if rFonts is not None:
                    for attr in ["eastAsia", "ascii", "hAnsi"]:
                        val = rFonts.get(qn(W, attr))
                        if val:
                            fonts_used.add(val)
        
        # Check if fonts are in font table
        if "word/fontTable.xml" in names:
            ft = ET.fromstring(z.read("word/fontTable.xml"))
            ft_fonts = {f.get(qn(W, "name")) for f in ft.findall(qn(W, "font"))}
            for font in fonts_used:
                if font not in ft_fonts and not any(f.lower() in ["times new roman", "cambria math"] for f in [font.lower()]):
                    warnings.append(f"Font {font} not found in font table")
    except Exception as e:
        warnings.append(f"Cannot check fonts: {e}")
    
    z.close()
    
    info = {
        "filename": filename,
        "files": names,
        "omath_display": omath_display,
        "omath_inline": omath_inline,
        "omath_total": omath_total,
        "sup_count": sup_count,
        "sub_count": sub_count,
        "a4": a4,
        "footer_refs": footer_refs,
        "page_fields": page_fields,
    }
    
    return {"errors": errors, "warnings": warnings, "info": info, "status": "PASS" if not errors else "FAIL"}


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_docx.py <file.docx>")
        sys.exit(1)
    
    result = validate(sys.argv[1])
    
    print(f"VERDICT: {result['status']} ({len(result['errors'])} errors, {len(result['warnings'])} warnings)")
    print(f"FILE: {result['filename']}")
    
    info = result.get("info", {})
    if info:
        print(f"OMML formulas: {info.get('omath_total', '?')} ({info.get('omath_display', 0)} display + {info.get('omath_inline', 0)} inline)")
        print(f"Superscript: {info.get('sup_count', 0)}")
        print(f"Subscript: {info.get('sub_count', 0)}")
        print(f"Footer refs: {info.get('footer_refs', 0)}")
        print(f"Footer PAGE fields: {info.get('page_fields', 0)}")
        print(f"A4 page: {info.get('a4', False)}")
        print(f"ZIP files: {len(info.get('files', []))}")
    
    for e in result.get("errors", []):
        print(f"ERROR: {e}")
    for w in result.get("warnings", []):
        print(f"WARNING: {w}")
    
    sys.exit(0 if result['status'] == "PASS" else 1)


if __name__ == "__main__":
    main()
