## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, read_financial_document

## Core analysis task: answer the user's query using the document text
analyze_financial_document = Task(
    description=(
        "The financial document has already been extracted and is provided in the context as 'document_text'. "
        "DO NOT try to read the PDF file again. Use the provided document_text and the user's query "
        "to produce a clear, structured analysis in plain text format (not JSON). "
        "Analyze the company's financial position, highlight key metrics, and directly address the user's question "
        "using only information from the provided document_text. "
        "If you need additional context, you may use the search tool for high-level public information."
    ),
    expected_output=(
        "A plain text analysis (NOT JSON) that includes:\n"
        "- A short executive summary of the document\n"
        "- Key financial highlights (revenue, margins, cash flow, leverage, if present)\n"
        "- Relevant commentary that answers the user's query\n"
        "- A brief, balanced discussion of risks and opportunities\n"
        "- A one-line disclaimer that this is informational only, not personalized advice"
    ),
    agent=financial_analyst,
    tools=[search_tool] if search_tool else [],
    async_execution=False,
)

## Optional supporting task: investment-focused insights
investment_analysis = Task(
    description=(
        "Based on the same financial document text and the user's query, identify "
        "potential investment-relevant insights (e.g., growth drivers, margin trends, "
        "capital allocation, competitive position). Do not tell the user exactly what "
        "to buy or sell; instead, explain how an investor might think about the "
        "business given the information available."
    ),
    expected_output=(
        "A short list (bullets are fine) covering:\n"
        "- Main fundamental strengths and weaknesses\n"
        "- Notable trends or inflection points in the numbers (if visible)\n"
        "- Questions or follow-ups a prudent investor should consider\n"
        "- A reminder that this is not investment advice"
    ),
    agent=investment_advisor,
    tools=[read_financial_document],
    async_execution=False,
)

## Optional supporting task: focused risk assessment
risk_assessment = Task(
    description=(
        "Using the financial document text, identify the key risks relevant to the "
        "company or instrument discussed. Consider financial risk (leverage, liquidity), "
        "business risk (competition, concentration), and macro/market risk where "
        "appropriate. Keep the tone measured and evidence-based."
    ),
    expected_output=(
        "A structured risk overview that includes:\n"
        "- 3–7 clearly described risks\n"
        "- Why each risk matters and how it might show up in results\n"
        "- Any mitigating factors mentioned in the document, if applicable\n"
        "- A reminder that all investments involve risk and past performance is "
        "not indicative of future results"
    ),
    agent=risk_assessor,
    tools=[read_financial_document],
    async_execution=False,
)


verification = Task(
    description=(
        "Check whether the uploaded file appears to be a financial or investment "
        "document (e.g., earnings report, financial statement, prospectus). If it "
        "does, briefly describe its type and main sections. If it does not, say so "
        "clearly."
    ),
    expected_output=(
        "A short paragraph that:\n"
        "- States whether the document appears to be financial in nature\n"
        "- Mentions any obvious key sections (e.g., income statement, balance sheet)\n"
        "- Notes if the content seems unsuitable for financial analysis"
    ),
    agent=verifier,
    tools=[read_financial_document],
    async_execution=False,
)
