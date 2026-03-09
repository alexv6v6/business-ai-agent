# 📊 Business AI Agent

> **An AI-powered business analyst that answers natural language questions about your business data — sales, invoices, customers, and products — and generates executive reports with real numbers.**

Built with **Groq (LLaMA 3.3-70b)**, **FastAPI**, and **Streamlit**. The agent autonomously selects the right tools to answer complex business questions and generate structured executive reports.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLaMA%203.3-F55036?style=flat-square&logo=groq&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.37-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

---

## 🎯 What It Does

Ask questions in natural language and get answers backed by real data:

| Question | Agent Action |
|---|---|
| *"Generate an executive report"* | Runs full KPI analysis across all datasets |
| *"Which customers have overdue invoices?"* | Queries invoice + customer data, calculates days overdue |
| *"What were our top products in Q1?"* | Filters sales by quarter, ranks by revenue |
| *"Who is at risk of churning?"* | Identifies customers with no purchases in 90+ days |
| *"How did this month compare to last?"* | Calculates MoM revenue growth |

**Sample executive report output:**
```
══════════════════════════════════════════════
  EXECUTIVE BUSINESS REPORT — March 09, 2026
══════════════════════════════════════════════
REVENUE KPIs
  Total Revenue (YTD):     $   626,020.50
  This Month:              $    57,254.50
  Last Month:              $    54,801.50
  MoM Growth:                      +4.5%
INVOICING
  Collection Rate:                  77.5%
  Overdue Invoices:                    27
  Amount at Risk:          $    96,770.68
CUSTOMERS
  Total / Active (90d):    40 / 0
  Retention Rate:                    0.0%
ALERTS
  - 2 products LOW STOCK
  - 27 overdue invoices: $96,770.68
RECOMMENDATIONS
  1. Collect overdue invoices: $96,770.68
  2. Restock: Email Automation Module, Priority Support Plan
  3. Revenue up MoM — scale winning channels
══════════════════════════════════════════════
```

---

## 🏗 Architecture

```
User Query (natural language)
        │
        ▼
  Groq API (LLaMA 3.3-70b)
  ┌─────────────────────────────┐
  │  Reasons → selects tools    │
  │  Executes → gets data       │
  │  Shows raw data + analysis  │
  └─────────────────────────────┘
        │
   ┌────┴────────────────────────────────┐
   │         5 Business Tools            │
   ├─────────────────────────────────────┤
   │ get_sales_summary(period)           │
   │ get_overdue_invoices(threshold)     │
   │ get_customer_analysis(top_n)        │
   │ get_product_performance()           │
   │ generate_executive_report()         │
   └─────────────────────────────────────┘
        │
   ┌────┴────────────────────────────────┐
   │         Data Layer (Pandas)         │
   │  sales.csv · invoices.csv           │
   │  customers.csv · products.csv       │
   └─────────────────────────────────────┘
```

**Interfaces:**
- `app.py` — Streamlit chat UI
- `api/main.py` — FastAPI REST API (`POST /ask`)

---

## 🚀 Quickstart

### 1. Clone & install

```bash
git clone https://github.com/alexv6v6/business-ai-agent.git
cd business-ai-agent

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Get a free Groq API key

Go to 👉 [console.groq.com](https://console.groq.com) → API Keys → Create API Key (no credit card required).

```bash
cp .env.example .env
# Add your key to .env:
# GROQ_API_KEY=gsk_...
```

### 3. Generate sample data

```bash
python data/generate_data.py
```

Creates 4 CSV files with realistic business data:
- `600` sales transactions across 2024
- `120` invoices with mixed payment statuses
- `40` customers across Enterprise, SMB and Startup segments
- `15` products across Software, AI Tools, Cloud, Services and Integration

### 4. Run the app

```bash
streamlit run app.py
```

### 4b. Or run the REST API

```bash
uvicorn api.main:app --reload
# Swagger docs at http://localhost:8000/docs
```

---

## 📁 Project Structure

```
business-ai-agent/
├── agent/
│   └── business_agent.py   # Groq agent loop + 5 business tools
├── api/
│   └── main.py             # FastAPI REST interface
├── data/
│   ├── generate_data.py    # Synthetic data generator
│   ├── sales.csv           # (generated)
│   ├── invoices.csv        # (generated)
│   ├── customers.csv       # (generated)
│   └── products.csv        # (generated)
├── app.py                  # Streamlit chat UI
├── requirements.txt
└── .env.example
```

---

## 🔌 REST API Usage

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "Which products are low on stock?"}'
```

```json
{
  "answer": "Product Performance:\n  [Integration] Email Automation Module\n    Revenue: $14,520.00 | Units: 66 | Stock: 3 *** LOW STOCK ***\n...",
  "query": "Which products are low on stock?"
}
```

---

## 🧠 How the Agent Works

The agent uses the **Groq SDK directly** (no LangChain agent wrapper) for maximum reliability:

```python
for _ in range(10):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=TOOLS_SCHEMA,
        tool_choice="auto",
    )
    # If LLM calls a tool → execute it, append result, loop
    # If LLM gives final answer → return raw data + analysis
```

Each tool is defined with a JSON schema that tells the LLM when and how to call it. The response always includes the **raw structured data** first, followed by the **LLM's business analysis**.

---

## 🔗 Related Projects

- [mini-rag-assistant](https://github.com/alexv6v6/mini-rag-assistant) — RAG over documents with Chroma + LangChain
- [rag-evaluador-modelos](https://github.com/alexv6v6/rag-evaluador-modelos) — LLM evaluation framework
- [api-facturas](https://github.com/alexv6v6/api-facturas) — FastAPI invoice management API
- [WhatsApp-AI-Bot-with-n8n](https://github.com/alexv6v6/WhatsApp-AI-Bot-with-n8n) — AI automation with n8n

---

## 📄 License

MIT
