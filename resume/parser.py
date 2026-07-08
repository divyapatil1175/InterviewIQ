import fitz


class ResumeParser:

    def extract_text(self, pdf_path: str):

        document = fitz.open(pdf_path)

        text = ""

        for page in document:

            text += page.get_text()

        document.close()

        return text.strip()