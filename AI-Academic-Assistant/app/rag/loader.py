from pathlib import Path
from pypdf import PdfReader


def load_pdf(file_path: str | Path) -> list[dict]:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF not found: {path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    try:
        reader = PdfReader(str(path), strict=False)

        if reader.is_encrypted:
            try:
                result = reader.decrypt("")
                if not result:
                    raise ValueError(
                        "Password-protected PDF is not supported."
                    )
            except Exception as exc:
                raise ValueError(
                    "Unable to open encrypted PDF."
                ) from exc

        if not reader.pages:
            raise ValueError("PDF contains no pages.")

        pages = []

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            text = page.extract_text() or ""

            cleaned = clean_page_text(text)

            if cleaned:
                pages.append({
                    "page_number": page_number,
                    "text": cleaned
                })

        if not pages:
            raise ValueError(
                "No extractable text found. "
                "This may be a scanned PDF requiring OCR."
            )

        return pages

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            f"PDF extraction failed: {exc}"
        ) from exc


def clean_page_text(text: str) -> str:

    lines = []

    for line in text.splitlines():

        cleaned = " ".join(line.split())

        if cleaned:
            lines.append(cleaned)

    return "\n".join(lines)