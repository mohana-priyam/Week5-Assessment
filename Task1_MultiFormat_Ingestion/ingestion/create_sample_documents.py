
from pathlib import Path
import fitz
from docx import Document
import zipfile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "documents"
DOCS.mkdir(parents=True, exist_ok=True)


def create_pdf(filename, title, content):
    path = DOCS / filename
    pdf = fitz.open()
    page = pdf.new_page()

    page.insert_text(
        (60, 60),
        title,
        fontsize=18
    )

    y = 110
    for line in content:
        page.insert_text(
            (60, y),
            line,
            fontsize=11
        )
        y += 25

    pdf.save(path)
    pdf.close()
    print(f"Created: {filename}")


# PDF 1: Text-based PDF
create_pdf(
    "hr_policy.pdf",
    "HR POLICY DOCUMENT",
    [
        "HR-204: Employees receive 18 annual leave days.",
        "Employees must obtain manager approval before leave.",
        "Salary revisions are reviewed annually by HR.",
        "Employees can access payslips through the employee portal."
    ]
)

# PDF 2: Simulated scanned PDF
# The page contains an embedded image rather than selectable text.
# This allows the ingestion pipeline to detect the need for OCR.
scan_path = DOCS / "safety_policy_scanned.pdf"

pdf = fitz.open()
page = pdf.new_page(width=595, height=842)

image = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 1200, 1600), False)
image.clear_with(255)

# Draw simulated scanned content into a PNG using a separate PDF page.
scan_page = fitz.open()
scan_page_obj = scan_page.new_page(width=595, height=842)
scan_page_obj.insert_text((55, 70), "WORKPLACE SAFETY POLICY", fontsize=18)
scan_page_obj.insert_text((55, 130), "SAFETY-101: Report workplace hazards immediately.", fontsize=11)
scan_page_obj.insert_text((55, 165), "Emergency exits must remain clear at all times.", fontsize=11)
scan_page_obj.insert_text((55, 200), "Employees must follow fire evacuation procedures.", fontsize=11)

pix = scan_page_obj.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
image_bytes = pix.tobytes("png")
page.insert_image(page.rect, stream=image_bytes)

pdf.save(scan_path)
pdf.close()
scan_page.close()

print("Created: safety_policy_scanned.pdf (image-only page)")


# DOCX document
doc = Document()
doc.add_heading("Employee Handbook", level=1)
doc.add_heading("Attendance Policy", level=2)
doc.add_paragraph(
    "Employees must record attendance every working day. "
    "Late arrivals should be reported to the manager."
)
doc.add_heading("Work From Home", level=2)
doc.add_paragraph(
    "Employees may work remotely with prior manager approval."
)
doc.add_heading("HR Contact", level=2)
doc.add_paragraph(
    "For policy questions, contact the Human Resources department."
)
doc.save(DOCS / "employee_handbook.docx")
print("Created: employee_handbook.docx")


# Excel XLSX with two sheets, using standard ZIP/XML support.
# This avoids the need to install openpyxl.
def create_xlsx(path):
    content_types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    workbook = """<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets>
<sheet name="Employees" sheetId="1" r:id="rId1"/>
<sheet name="LeaveBalances" sheetId="2" r:id="rId2"/>
</sheets>
</workbook>"""

    workbook_rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
</Relationships>"""

    sheet1 = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetData>
<row r="1"><c r="A1" t="inlineStr"><is><t>emp_id</t></is></c><c r="B1" t="inlineStr"><is><t>name</t></is></c><c r="C1" t="inlineStr"><is><t>department</t></is></c></row>
<row r="2"><c r="A2"><v>101</v></c><c r="B2" t="inlineStr"><is><t>Arun</t></is></c><c r="C2" t="inlineStr"><is><t>IT</t></is></c></row>
<row r="3"><c r="A3"><v>102</v></c><c r="B3" t="inlineStr"><is><t>Priya</t></is></c><c r="C3" t="inlineStr"><is><t>HR</t></is></c></row>
</sheetData>
</worksheet>"""

    sheet2 = """<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<sheetData>
<row r="1"><c r="A1" t="inlineStr"><is><t>emp_id</t></is></c><c r="B1" t="inlineStr"><is><t>leave_balance</t></is></c></row>
<row r="2"><c r="A2"><v>101</v></c><c r="B2"><v>12</v></c></row>
<row r="3"><c r="A3"><v>102</v></c><c r="B3"><v>15</v></c></row>
</sheetData>
</worksheet>"""

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("xl/workbook.xml", workbook)
        z.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        z.writestr("xl/worksheets/sheet1.xml", sheet1)
        z.writestr("xl/worksheets/sheet2.xml", sheet2)

    print("Created: employee_data.xlsx (2 sheets)")


create_xlsx(DOCS / "employee_data.xlsx")

print("\nTASK 1 SAMPLE DOCUMENTS CREATED!")
print("Total source files: 4")
print("PDF: 2 (one image-only scanned page)")
print("DOCX: 1")
print("Excel: 1 (2 sheets)")
print("Output folder:", DOCS)