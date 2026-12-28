#!/usr/bin/env python3
"""Inspect actual exported decks for bounded structural regressions, not PDF/UA."""
import argparse
import json
from pathlib import Path

from pypdf import PdfReader
from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject

def deref(value):
    return value.get_object() if hasattr(value, "get_object") else value

def ref_key(ref):
    if isinstance(ref, IndirectObject):
        return (ref.idnum, ref.generation)
    return None

def items(node):
    node = deref(node)
    if isinstance(node, ArrayObject):
        return node
    return [node] if node is not None else []

def inspect(path):
    pdf = PdfReader(path)
    root = pdf.trailer["/Root"]
    page_numbers = {ref_key(p.indirect_reference): i for i, p in enumerate(pdf.pages, 1)}
    headings, tags, links = [], [], []
    marks = deref(root.get("/MarkInfo")) or {}
    marked = deref(marks.get("/Marked"))
    is_marked = getattr(marked, "value", marked) is True
    tree = deref(root.get("/StructTreeRoot"))
    seen = set()

    def walk(raw, inherited_page=None):
        key = ref_key(raw)
        node = deref(raw)
        if not isinstance(node, DictionaryObject):
            return set()
        if key is not None:
            if key in seen:
                return set()
            seen.add(key)
        page = page_numbers.get(ref_key(node.raw_get("/Pg")) if "/Pg" in node else None, inherited_page)
        kind = str(node.get("/S", ""))
        current = set()
        if page is not None:
            current.add(page)
        if kind:
            tags.append(kind)
        index = None
        if kind in {"/H", "/H1", "/H2", "/H3", "/H4", "/H5", "/H6"}:
            index = len(headings)
            headings.append({"tag": kind, "pages": []})
        if kind == "/Link":
            links.append(kind)
        for child in items(node.get("/K")):
            current.update(walk(child, page))
        if index is not None:
            headings[index]["pages"] = sorted(current)
        return current

    if tree:
        for child in items(tree.get("/K")):
            walk(child)
    source_links = 0
    pages = []
    for i, p in enumerate(pdf.pages, 1):
        text = p.extract_text() or ""
        source_links += sum(deref(a).get("/Subtype") == "/Link" for a in p.get("/Annots", []))
        pages.append({"page": i, "width": float(p.mediabox.width), "height": float(p.mediabox.height),
                      "characters": len("".join(text.split())), "struct_parents": p.get("/StructParents")})
    heading_pages = [h["pages"][0] for h in headings if len(h["pages"]) == 1]
    errors = []
    if not pdf.metadata or not str(pdf.metadata.title or "").strip():
        errors.append("missing document title")
    if not str(root.get("/Lang", "")).lower().startswith("en"):
        errors.append("missing or unexpected document language")
    if not tree or not is_marked or not tree.get("/ParentTree"):
        errors.append("missing marked structure or parent tree")
    if len(pages) != 8 or any(abs(p["width"]-576)>1 or abs(p["height"]-720)>1 or p["characters"]<80 for p in pages):
        errors.append("expected eight extractable 8x10 pages")
    if any(p["struct_parents"] is None for p in pages):
        errors.append("page missing StructParents")
    if set(heading_pages) != set(range(1, 9)) or heading_pages != sorted(heading_pages):
        errors.append("structure heading page coverage/order incomplete")
    if not any(t in {"/H1", "/H"} for t in tags):
        errors.append("no top-level heading")
    role_map = deref(tree.get("/RoleMap")) if tree else None
    for tag in ("/Em", "/Strong"):
        if pdf.pdf_header.startswith("%PDF-1.") and tag in tags and (not role_map or role_map.get(tag) != "/Span"):
            errors.append(f"PDF 1.4 compatibility: {tag} must map to /Span")
    if source_links and len(links) < source_links:
        errors.append("printed hyperlink without sufficient Link tags")
    return {"file": str(path), "title": str(pdf.metadata.title or "") if pdf.metadata else "",
            "language": str(root.get("/Lang", "")), "marked": is_marked,
            "heading_tags": headings, "link_annotations": source_links, "link_tags": len(links),
            "pages": pages, "errors": errors}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("dist"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    results = []
    for i in range(1, 25):
        path = args.root / "social" / f"module-{i:02d}" / "QUESTIONS.pdf"
        if not path.is_file():
            results.append({"file": str(path), "errors": ["missing PDF"]})
            continue
        results.append(inspect(path))
    report = {"scope": "structural metadata and heading-page checks only; not reading-order or PDF/UA certification",
              "passed": sum(not r["errors"] for r in results), "total": len(results), "results": results}
    out = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(out + "\n", encoding="utf-8")
    print(out)
    return 0 if report["passed"] == report["total"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
