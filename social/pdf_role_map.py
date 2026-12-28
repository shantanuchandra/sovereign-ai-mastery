"""Map Chromium PDF 2.0 emphasis roles to compatible PDF 1.x standard tags.

Preserve original semantic role keys, visual appearance, links and structure.
This is not a PDF/UA conformance transformation.
"""
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject, NameObject

def map_emphasis_roles(path: Path):
    if not PdfReader(path).pdf_header.startswith("%PDF-1."):
        return
    writer = PdfWriter(clone_from=path)
    tree = writer.root_object["/StructTreeRoot"]
    role_map = tree.get("/RoleMap")
    if role_map is None:
        role_map = DictionaryObject()
        tree[NameObject("/RoleMap")] = role_map
    else:
        role_map = role_map.get_object()
    for key in ("/Em", "/Strong"):
        existing = role_map.get(key)
        if existing is not None and existing != "/Span":
            raise ValueError(f"Unexpected {key} role mapping: {existing}")
        role_map[NameObject(key)] = NameObject("/Span")
    temporary = path.with_suffix(".role-map.tmp")
    try:
        writer.write(temporary)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
