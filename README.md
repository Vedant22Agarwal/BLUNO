# Trade Finance Query Resolver Agent

A Trade Finance AI Assistant built using **FastAPI**, **LangGraph**, **LangChain**, and **Groq LLM**. The agent answers trade finance questions by reasoning over structured Excel data instead of relying on the LLM's internal knowledge.

---

# Features

- ReAct-based AI agent
- FastAPI REST API
- Excel dataset as the knowledge source
- Company information lookup
- Country sanction/clearance lookup
- Credit limit lookup
- Exposure lookup
- Shipment lookup
- Trade eligibility analysis
- Logging with Loguru
- Swagger UI for API testing

---

# Tech Stack

- Python 3.11+
- FastAPI
- LangGraph
- LangChain
- Groq (Llama-3.3-70B)
- Pandas
- OpenPyXL
- Loguru

---

# Project Structure

```
BLUNO/
│
├── app/
│   ├── agent.py
│   ├── config.py
│   ├── loader.py
│   ├── logger.py
│   ├── main.py
│   ├── models.py
│   ├── prompts.py
│   └── tools.py
│
├── data/
│   └── Bluno_TradeFinanceAgent_Dataset_v1.xlsx
│
├── logs/
│
├── .env.example
├── pyproject.toml
├── README.md
└── .gitignore
```

---

# Installation

Clone the repository

```bash
git clone <repository-url>
cd BLUNO
```

Install dependencies

```bash
uv sync
```

or

```bash
pip install -r requirements.txt
```

Create a `.env`

```text
GROQ_API_KEY=your_groq_api_key
```

Run the application

```bash
uvicorn app.main:app --reload
```

Open Swagger

```
http://127.0.0.1:8000/docs
```

---

# API

## POST /ask

Example Request

```json
{
  "question": "Can ACME Exports trade with Germany?"
}
```

Example Response

```json
{
  "answer": "ACME Exports is eligible to trade with Germany. The company has VERIFIED KYC status, Germany is CLEARED for trade, and the company has $320,000 available credit after accounting for outstanding exposure."
}
```

---

# Agent Design

## Framework

The solution is implemented using:

- LangGraph
- LangChain
- Groq Llama-3.3-70B
- FastAPI

The LangGraph **ReAct Agent** is responsible for deciding which tools to invoke based on the user's question. Instead of embedding business logic inside the LLM, the agent retrieves structured information from tools and then generates a natural language response.

Workflow:

```
User Question
        │
        ▼
 FastAPI Endpoint
        │
        ▼
 LangGraph ReAct Agent
        │
        ▼
 Tool Selection
        │
        ▼
 Excel Dataset
        │
        ▼
 Tool Results
        │
        ▼
 Final Natural Language Answer
```

---

# Tools

The following tools were implemented.

## 1. get_company_info

Purpose

Returns company details including

- Company ID
- Company Name
- KYC Status
- Destination Country

---

## 2. get_country_clearance

Purpose

Checks whether a destination country is

- CLEARED
- RESTRICTED
- SANCTIONED

---

## 3. get_credit_limit

Purpose

Returns the approved credit limit for a company.

---

## 4. get_exposure

Purpose

Returns the current outstanding exposure for a company.

---

## 5. get_shipments

Purpose

Returns shipment history including

- Buyer
- Amount
- Shipment Status

---

## 6. check_trade_eligibility

Purpose

Combines information from multiple tools to determine whether a company is eligible for trade.

The decision considers:

- KYC Status
- Country Clearance
- Credit Limit
- Outstanding Exposure
- Available Credit

This tool demonstrates multi-step reasoning over structured business data.

---

# Tool Budget

The agent only invokes tools relevant to the user's query.

Examples

**Question**

```
What is the credit limit of ACME Exports?
```

Only invokes

```
get_credit_limit()
```

---

**Question**

```
Can ACME Exports trade with Germany?
```

Invokes

```
get_company_info()
get_country_clearance()
get_credit_limit()
get_exposure()
```

No unnecessary tool calls are made.

---

# Multi-Entity Questions

The agent supports reasoning across multiple business entities.

For example

```
Tell me about ACME Exports.
```

requires information from

- Company
- Sanctions
- Credit Limits
- Exposure
- Shipments

The ReAct agent automatically gathers information from multiple tools before producing the final response.

---

# Preventing Fabricated Answers

The agent never relies on the LLM to invent business data.

Instead

- All business information comes from the Excel dataset.
- Missing records are explicitly reported.
- Unknown companies return an appropriate "not found" response.
- The LLM only summarizes tool outputs and does not generate unsupported values.

This reduces hallucinations and ensures answers remain grounded in the available data.

---

# Structured Answer and Tool Call Trail

Each user query follows this pipeline.

```
Question
    │
    ▼
ReAct Agent
    │
    ▼
Tool Selection
    │
    ▼
Tool Execution
    │
    ▼
Structured Tool Output
    │
    ▼
Natural Language Response
```

Internally, LangGraph maintains the sequence of tool invocations before the final answer is generated.

The API exposes only the final natural-language response to the client.

---

# Logging

Application logging is implemented using **Loguru**.

Logs include

- Incoming user queries
- Generated responses
- Runtime errors

Log files are stored in

```
logs/app.log
```

---

# Assumptions

The implementation makes the following assumptions.

1. Company names are unique.
2. Credit limit and exposure are available for every valid company.
3. Country names match exactly across all dataset sheets.
4. The Excel dataset is treated as the single source of truth.
5. Missing records are reported instead of inferred.
6. Trade eligibility is determined using:
   - VERIFIED KYC
   - CLEARED destination country
   - Positive available credit
7. Shipment data is assumed to be complete and up to date.
8. The LLM is used only for orchestration and response generation, not for generating business facts.

---

# Future Improvements

- Add conversation memory.
- Support multiple companies in a single query.
- Add streaming responses.
- Integrate a production database instead of Excel.
- Add authentication and rate limiting.
- Return tool traces in the API for debugging.

---

# Author

Vedant Agarwal

B.Tech, Electrical Engineering

IIT (ISM) Dhanbad