import fitz
from pathlib import Path

pdf_path = Path(
    "Task1_MultiFormat_Ingestion/documents/hr_policy.pdf"
)

doc = fitz.open(pdf_path)

page = doc[0]
page.insert_text(
    (50, 750),
    "Additional policy: Employees must submit leave requests "
    "at least three working days in advance.",
    fontsize=10
)

temp_path = pdf_path.with_name("hr_policy_updated.pdf")
doc.save(temp_path)
doc.close()

temp_path.replace(pdf_path)

print("HR policy PDF updated successfully!")

