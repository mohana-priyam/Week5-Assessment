from pathlib import Path
from datetime import datetime, timezone
import zipfile
import xml.etree.ElementTree as ET

import pymupdf
from docx import Document


def load_document(path):
    """
    Load PDF, DOCX and XLSX documents.

    Returns a list of dictionaries:
    {
        text,
        source,
        page_or_section
    }
    """

    path = Path(path)
    extension = path.suffix.lower()
    results = []

    # PDF ingestion
    if extension == ".pdf":
        pdf = pymupdf.open(path)

        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text").strip()

            if text:
                results.append({
                    "text": text,
                    "source": path.name,
                    "page_or_section": f"Page {page_number}",
                    "status": "EXTRACTED"
                })
            else:
                results.append({
                    "text": "",
                    "source": path.name,
                    "page_or_section": f"Page {page_number}",
                    "status": "OCR_REQUIRED"
                })

        pdf.close()

    # DOCX ingestion
    elif extension == ".docx":
        doc = Document(path)

        current_section = "Document"

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()

            if not text:
                continue

            if paragraph.style.name.startswith("Heading"):
                current_section = text
            else:
                results.append({
                    "text": text,
                    "source": path.name,
                    "page_or_section": current_section,
                    "status": "EXTRACTED"
                })

        # Extract DOCX tables too
        for table_number, table in enumerate(doc.tables, start=1):
            for row_number, row in enumerate(table.rows, start=1):
                values = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                results.append({
                    "text": " | ".join(values),
                    "source": path.name,
                    "page_or_section": f"Table {table_number}, Row {row_number}",
                    "status": "EXTRACTED"
                })

    # XLSX ingestion using built-in ZIP and XML
    elif extension == ".xlsx":
        namespace = {
            "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
            "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
            "pkg": "http://schemas.openxmlformats.org/package/2006/relationships"
        }

        with zipfile.ZipFile(path, "r") as workbook_zip:

            shared_strings = []

            if "xl/sharedStrings.xml" in workbook_zip.namelist():
                root = ET.fromstring(
                    workbook_zip.read("xl/sharedStrings.xml")
                )

                for item in root.findall("main:si", namespace):
                    shared_strings.append(
                        "".join(
                            node.text or ""
                            for node in item.findall(".//main:t", namespace)
                        )
                    )

            workbook_root = ET.fromstring(
                workbook_zip.read("xl/workbook.xml")
            )

            relationships_root = ET.fromstring(
                workbook_zip.read("xl/_rels/workbook.xml.rels")
            )

            relationship_map = {}

            for relationship in relationships_root:
                relationship_map[relationship.attrib["Id"]] = (
                    relationship.attrib["Target"]
                )

            sheets = workbook_root.findall(
                "main:sheets/main:sheet", namespace
            )

            for sheet in sheets:
                sheet_name = sheet.attrib["name"]
                relationship_id = sheet.attrib[
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
                ]

                target = relationship_map[relationship_id]
                sheet_path = "xl/" + target.lstrip("/")

                if sheet_path not in workbook_zip.namelist():
                    sheet_path = "xl/" + target.replace("../", "")

                sheet_root = ET.fromstring(
                    workbook_zip.read(sheet_path)
                )

                for row_number, row in enumerate(
                    sheet_root.findall(".//main:row", namespace),
                    start=1
                ):
                    values = []

                    for cell in row.findall("main:c", namespace):
                        value_node = cell.find("main:v", namespace)

                        if value_node is None:
                            inline = cell.find("main:is", namespace)
                            value = (
                                "".join(
                                    t.text or ""
                                    for t in inline.findall(".//main:t", namespace)
                                )
                                if inline is not None else ""
                            )
                        else:
                            value = value_node.text or ""

                            if cell.attrib.get("t") == "s":
                                value = shared_strings[int(value)]

                        values.append(value)

                    if values:
                        results.append({
                            "text": " | ".join(values),
                            "source": path.name,
                            "page_or_section": (
                                f"Sheet: {sheet_name}, Row: {row_number}"
                            ),
                            "status": "EXTRACTED"
                        })

    else:
        raise ValueError(f"Unsupported document format: {extension}")

    return results


if __name__ == "__main__":
    folder = Path(__file__).resolve().parents[1] / "documents"

    print("DOCUMENT LOADER TEST")
    print("=" * 55)

    for file_path in sorted(folder.iterdir()):
        if file_path.suffix.lower() not in [".pdf", ".docx", ".xlsx"]:
            continue

        items = load_document(file_path)

        print(f"\nFile: {file_path.name}")
        print(f"Extracted items: {len(items)}")

        for item in items:
            print(
                item["page_or_section"],
                "|",
                item["status"],
                "|",
                item["text"][:100]
            )

    print("\nDOCUMENT LOADER TEST COMPLETED")

