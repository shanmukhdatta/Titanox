import io
import shutil
import unittest

from docx import Document
from openpyxl import Workbook
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfWriter
from pypdf.generic import (DecodedStreamObject, DictionaryObject, NameObject)
from titanox.extract import extract, IntakeError, MAX_UPLOAD


def pdf_text(value):
    w=PdfWriter()
    page=w.add_blank_page(width=610,height=792)
    n=NameObject
    font=DictionaryObject({n("/Type"):n("/Font"),n("/Subtype"):n("/Type1"),n("/BaseFont"):n("/Helvetica")})
    page[n("/Resources")]=DictionaryObject({n("/Font"):DictionaryObject({n("/F1"):w._add_object(font)})})
    stream=DecodedStreamObject()
    stream.set_data(("BT /F1 18 Tf 60 700 Td ("+value+") Tj ET").encode("ascii"))
    page[n("/Contents")]=w._add_object(stream)
    out=io.BytesIO()
    w.write(out)
    return out.getvalue()


class FormatTest(unittest.TestCase):
    def test_pdf(self):
        r=extract("report.pdf",pdf_text("FACT case.hours = 93 h"))["regions"][0]
        self.assertIn("page 1",r["locator"])
        self.assertEqual(r["text"],"FACT case.hours = 93 h")

    def test_docx(self):
        d=Document()
        d.add_paragraph("RULE training: case.hours >= 80 h")
        out=io.BytesIO()
        d.save(out)
        r=extract("policy.docx",out.getvalue())["regions"][0]
        self.assertIn("paragraph 1",r["locator"])
        self.assertEqual(r["text"],"RULE training: case.hours >= 80 h")

    def test_csv(self):
        r=extract("book.csv",b'field,value,unit\ncase.hours,93,hrs\n')["regions"]
        self.assertEqual(r[0]["quality"],"schema")
        self.assertIn("A2:B2, C2",r[1]["locator"])
        self.assertEqual(r[1]["statement"],"FACT case.hours = 93 hrs")

    def test_xlsx_and_formula_rejected(self):
        w=Workbook()
        w.active.title="Readings"
        w.active.append(["field","value","unit"])
        w.active.append(["case.hours",93,"h"])
        o=io.BytesIO()
        w.save(o)
        r=extract("book.xlsx",o.getvalue())["regions"][1]
        self.assertEqual(r["statement"],"FACT case.hours = 93 h")
        self.assertIn("sheet Readings",r["locator"])
        w.active["B2"]="=1+92"
        o=io.BytesIO()
        w.save(o)
        with self.assertRaisesRegex(IntakeError,"Formula"):
            extract("book.xlsx",o.getvalue())

    @unittest.skipUnless(shutil.which("tesseract"),"Local OCR engine unavailable")
    def test_png_and_jpeg_are_review_only(self):
        image=Image.new("RGB",(1000,240),"white")
        ImageDraw.Draw(image).text((65,65),"Training Record 93 hours",fill="black",font=ImageFont.load_default(size=48))
        for ext,fmt in [(".png","PNG"),(".jpg","JPEG")]:
            with self.subTest(ext=ext):
                o=io.BytesIO(); image.save(o,fmt)
                r=extract("record"+ext,o.getvalue())["regions"]
                self.assertTrue(r)
                self.assertTrue(all(x["quality"]=="review" and len(x["box"])==4 for x in r))
                self.assertIn("93"," ".join(x["text"] for x in r))

    def test_malformed_and_oversized(self):
        for ext in [".pdf",".docx",".xlsx",".csv",".png",".jpeg"]:
            with self.subTest(ext=ext),self.assertRaises(IntakeError):
                extract("bad"+ext,b"\xffnot a document\x00")
        with self.assertRaises(IntakeError):
            extract("oversized.txt",b"a"*(MAX_UPLOAD+1))


if __name__=="__main__":
    unittest.main()
