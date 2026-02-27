## Importing libraries and files
import os
from dotenv import load_dotenv
from pypdf import PdfReader
from crewai.tools import tool

load_dotenv()

try:
    from crewai_tools import SerperDevTool
    search_tool = SerperDevTool()
except ImportError:
    # If SerperDevTool is not available, create a dummy tool
    search_tool = None


@tool("Read Financial Document")
def read_financial_document(path: str = "data/sample.pdf") -> str:
    """
    Read and lightly clean text content from a PDF financial document.

    Args:
        path: Path of the PDF file.

    Returns:
        Full financial document text as a single string.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF file not found at path: {path}")

    reader = PdfReader(path)
    pages_text = []

    for page in reader.pages:
        content = page.extract_text() or ""

        # Normalize excessive blank lines
        while "\n\n" in content:
            content = content.replace("\n\n", "\n")

        pages_text.append(content.strip())

    full_report = "\n\n".join(pages_text).strip()
    return full_report


def read_pdf_file(path: str = "data/sample.pdf") -> str:
    """
    Helper function to read PDF files directly (not a CrewAI tool).
    Used by main.py to extract document text before passing to crew.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"PDF file not found at path: {path}")

    reader = PdfReader(path)
    pages_text = []

    for page in reader.pages:
        content = page.extract_text() or ""
        while "\n\n" in content:
            content = content.replace("\n\n", "\n")
        pages_text.append(content.strip())

    return "\n\n".join(pages_text).strip()


class FinancialDocumentTool:
    @staticmethod
    def read_data_tool(path: str = "data/sample.pdf") -> str:
        """
        Read and lightly clean text content from a PDF financial document.

        Args:
            path: Path of the PDF file.

        Returns:
            Full financial document text as a single string.
        """
        return read_pdf_file(path)


class InvestmentTool:
    @staticmethod
    def analyze_investment_tool(financial_document_data: str) -> str:
        """
        Placeholder for structured investment analysis on the document text.

        Currently returns a short message describing that the main analysis
        is performed by the LLM agents.
        """
        text_length = len(financial_document_data or "")
        return (
            "Structured investment analysis is primarily handled by the LLM-based "
            f"agents. (Document length: {text_length} characters)."
        )


class RiskTool:
    @staticmethod
    def create_risk_assessment_tool(financial_document_data: str) -> str:
        """
        Placeholder for rule-based risk assessment on the document text.

        This can be extended with custom heuristics if needed.
        """
        text_length = len(financial_document_data or "")
        return (
            "Baseline risk assessment is currently performed by the LLM agents; "
            f"no additional rule-based scoring implemented yet. "
            f"(Document length: {text_length} characters)."
        )