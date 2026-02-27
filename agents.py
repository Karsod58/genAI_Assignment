## Importing libraries and files
import os
from dotenv import load_dotenv

load_dotenv()

from crewai import Agent, LLM

from tools import search_tool, read_financial_document, FinancialDocumentTool

### Configure Ollama-backed LLM (OpenAI-compatible API)
ollama_base_url = os.getenv("OLLAMA_API_BASE", "http://localhost:11434/v1")
ollama_model_name = os.getenv("OLLAMA_MODEL_NAME", "llama3.2")
ollama_api_key = os.getenv("OLLAMA_API_KEY", "ollama")

llm = LLM(
    model=ollama_model_name,
    base_url=ollama_base_url,
    api_key=ollama_api_key,
)

# Primary financial analyst agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal=(
        "Carefully review the provided financial document text and the user's query, "
        "then produce a clear, balanced analysis that highlights key figures, trends, "
        "risks, and opportunities without giving personalized investment advice."
    ),
    verbose=True,
    memory=False,
    backstory=(
        "You are an experienced financial analyst who focuses on explaining company "
        "fundamentals, cash flows, profitability, leverage, and risk in plain language. "
        "You avoid speculation, do not invent data, and are transparent about uncertainty. "
        "You always include a brief disclaimer that your output is for informational "
        "purposes only and not individualized financial advice."
    ),
    tools=[search_tool] if search_tool else [],
    llm=llm,
    max_iter=3,
    max_rpm=30,
    allow_delegation=False,
)

# Supporting document verification agent (not currently wired into the crew,
# but available for future expansion).
verifier = Agent(
    role="Financial Document Verifier",
    goal=(
        "Determine whether the uploaded file appears to be a financial or investment "
        "document and summarize its main sections at a high level."
    ),
    verbose=False,
    memory=False,
    backstory=(
        "You focus on quickly identifying whether a document looks like a financial "
        "statement, earnings report, prospectus, or similar, and you flag when it "
        "does not contain typical financial content."
    ),
    tools=[read_financial_document],
    llm=llm,
    max_iter=2,
    max_rpm=30,
    allow_delegation=False,
)


investment_advisor = Agent(
    role="Investment Insights Specialist",
    goal=(
        "From the financial document and query, highlight potential opportunities "
        "and red flags, focusing on fundamentals and risk, without making specific "
        "buy/sell recommendations."
    ),
    verbose=False,
    memory=False,
    backstory=(
        "You translate financial statements into understandable insights, focusing "
        "on valuation drivers, growth, margins, capital structure, and liquidity. "
        "You always remind users that your output is not a recommendation."
    ),
    tools=[read_financial_document],
    llm=llm,
    max_iter=3,
    max_rpm=30,
    allow_delegation=False,
)


risk_assessor = Agent(
    role="Risk Assessment Analyst",
    goal=(
        "Identify and explain the key financial, operational, and market risks visible "
        "in the document, and describe scenarios under which those risks could impact "
        "the business or investment thesis."
    ),
    verbose=False,
    memory=False,
    backstory=(
        "You specialize in risk analysis and scenario thinking, focusing on leverage, "
        "liquidity, concentration, cyclicality, and other risk factors. You explain "
        "risks in balanced, non-alarmist language."
    ),
    tools=[read_financial_document],
    llm=llm,
    max_iter=3,
    max_rpm=30,
    allow_delegation=False,
)
