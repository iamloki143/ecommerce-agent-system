
from pathlib import Path
import csv
import json
from html.parser import HTMLParser

from pypdf import PdfReader
from docx import Document as DocxDocument
from openpyxl import load_workbook
from pptx import Presentation

from langchain_core.documents import Document


# --------------------------------------------------
# 1. SUPPORTED FILE FORMATS
# --------------------------------------------------

SUPPORTED_FORMATS = {
    ".pdf",
    ".docx",
    ".txt",
    ".md",
    ".csv",
    ".json",
    ".html",
    ".htm",
    ".xlsx",
    ".pptx",
}


# --------------------------------------------------
# 2. HTML TEXT EXTRACTOR
# --------------------------------------------------

class HTMLTextExtractor(HTMLParser):

    def __init__(self):
        super().__init__()
        self.text_parts = []

    def handle_data(self, data):
        text = data.strip()

        if text:
            self.text_parts.append(text)

    def get_text(self):
        return "\n".join(self.text_parts)


# --------------------------------------------------
# 3. PDF LOADER
# --------------------------------------------------

def load_pdf(file_path: Path):

    documents = []

    reader = PdfReader(str(file_path))

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():

            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": str(file_path),
                        "page": page_number,
                        "file_type": "pdf",
                    }
                )
            )

    return documents


# --------------------------------------------------
# 4. DOCX LOADER
# --------------------------------------------------

def load_docx(file_path: Path):

    doc = DocxDocument(str(file_path))

    content = []

    for paragraph in doc.paragraphs:

        if paragraph.text.strip():
            content.append(paragraph.text)

    for table in doc.tables:

        for row in table.rows:

            row_content = [
                cell.text.strip()
                for cell in row.cells
            ]

            content.append(" | ".join(row_content))

    return [
        Document(
            page_content="\n".join(content),
            metadata={
                "source": str(file_path),
                "file_type": "docx",
            }
        )
    ] if content else []


# --------------------------------------------------
# 5. TEXT AND MARKDOWN LOADER
# --------------------------------------------------

def load_text(file_path: Path):

    content = file_path.read_text(
        encoding="utf-8"
    )

    if not content.strip():
        return []

    return [
        Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "file_type": file_path.suffix.lstrip("."),
            }
        )
    ]


# --------------------------------------------------
# 6. CSV LOADER
# --------------------------------------------------

def load_csv(file_path: Path):

    rows = []

    with file_path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)

        for row in reader:

            if any(cell.strip() for cell in row):
                rows.append(" | ".join(row))

    if not rows:
        return []

    return [
        Document(
            page_content="\n".join(rows),
            metadata={
                "source": str(file_path),
                "file_type": "csv",
            }
        )
    ]


# --------------------------------------------------
# 7. JSON LOADER
# --------------------------------------------------

def load_json(file_path: Path):

    with file_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    content = json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    )

    return [
        Document(
            page_content=content,
            metadata={
                "source": str(file_path),
                "file_type": "json",
            }
        )
    ]


# --------------------------------------------------
# 8. HTML LOADER
# --------------------------------------------------

def load_html(file_path: Path):

    content = file_path.read_text(
        encoding="utf-8"
    )

    parser = HTMLTextExtractor()
    parser.feed(content)

    text = parser.get_text()

    if not text.strip():
        return []

    return [
        Document(
            page_content=text,
            metadata={
                "source": str(file_path),
                "file_type": "html",
            }
        )
    ]


# --------------------------------------------------
# 9. EXCEL LOADER
# --------------------------------------------------

def load_excel(file_path: Path):

    documents = []

    workbook = load_workbook(
        filename=str(file_path),
        read_only=True,
        data_only=True
    )

    try:

        for sheet in workbook.worksheets:

            rows = []

            for row in sheet.iter_rows(values_only=True):

                values = [
                    str(value)
                    for value in row
                    if value is not None
                ]

                if values:
                    rows.append(" | ".join(values))

            if rows:

                documents.append(
                    Document(
                        page_content="\n".join(rows),
                        metadata={
                            "source": str(file_path),
                            "sheet": sheet.title,
                            "file_type": "xlsx",
                        }
                    )
                )

    finally:
        workbook.close()

    return documents


# --------------------------------------------------
# 10. POWERPOINT LOADER
# --------------------------------------------------

def load_powerpoint(file_path: Path):

    documents = []

    presentation = Presentation(str(file_path))

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        content = []

        for shape in slide.shapes:

            if hasattr(shape, "text") and shape.text.strip():
                content.append(shape.text)

            if shape.has_table:

                for row in shape.table.rows:

                    values = [
                        cell.text.strip()
                        for cell in row.cells
                    ]

                    content.append(" | ".join(values))

        if content:

            documents.append(
                Document(
                    page_content="\n".join(content),
                    metadata={
                        "source": str(file_path),
                        "slide": slide_number,
                        "file_type": "pptx",
                    }
                )
            )

    return documents


# --------------------------------------------------
# 11. DOCUMENT LOADER DISPATCHER
# --------------------------------------------------

def load_document(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"Path is not a file: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported document format: {extension}"
        )

    loaders = {
        ".pdf": load_pdf,
        ".docx": load_docx,
        ".txt": load_text,
        ".md": load_text,
        ".csv": load_csv,
        ".json": load_json,
        ".html": load_html,
        ".htm": load_html,
        ".xlsx": load_excel,
        ".pptx": load_powerpoint,
    }

    return loaders[extension](file_path)


# --------------------------------------------------
# 12. LOAD ALL DOCUMENTS FROM DIRECTORY
# --------------------------------------------------

def load_all_documents(directory):

    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Knowledge base directory not found: {directory}"
        )

    if not directory.is_dir():
        raise ValueError(
            f"Knowledge base path is not a directory: {directory}"
        )

    documents = []

    for file_path in sorted(directory.rglob("*")):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        loaded_documents = load_document(file_path)

        documents.extend(loaded_documents)

    return documents
