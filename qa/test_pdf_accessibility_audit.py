import tempfile
import unittest
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import BooleanObject, DictionaryObject, NameObject
from pdf_accessibility_audit import inspect

class PDFStructureAuditTest(unittest.TestCase):
    def test_eight_blank_titled_pages_are_not_accessible(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf = Path(tmp) / "blank.pdf"
            writer = PdfWriter()
            writer.root_object[NameObject("/MarkInfo")] = DictionaryObject({NameObject("/Marked"): BooleanObject(False)})
            writer.add_metadata({"/Title": "Synthetic test deck"})
            for _ in range(8):
                writer.add_blank_page(width=576, height=720)
            writer.write(pdf)
            result = inspect(pdf)
            self.assertFalse(result["marked"])
            self.assertEqual(len(result["pages"]), 8)
            self.assertIn("missing marked structure or parent tree", result["errors"])
            self.assertIn("missing or unexpected document language", result["errors"])
            self.assertIn("structure heading page coverage/order incomplete", result["errors"])
