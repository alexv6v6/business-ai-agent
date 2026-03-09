import os
import pandas as pd
from dotenv import load_dotenv
from groq import Groq
from langchain_core.tools import tool

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(_ROOT, ".env"))

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

def load_data():
    sales     = pd.read_csv(os.path.join(DATA_DIR, "sales.csv"), parse_dates=["date"])
    invoices  = pd.read_csv(os.path.join(DATA_DIR, "invoices.csv"), parse_dates=["due_date", "issue_date"])
    customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
    products  = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
    return sales, invoices, customers, products

# ── Business logic functions ───────────────────────────────────────────────────

def _sales_summary(period: str = "all") -> str:
    sales, _, _, products = load_data()
    df = sales.copy()
    quarter_map = {"Q1": [1,2,3], "Q2": [4,5,6], "Q3": [7,8,9], "Q4": [10,11,12]}
    month_map = {"january":1,"february":2,"march":3,"april":4,"may":5,"june":6,
                 "july":7,"august":8,"september":9,"october":10,"november":11,"december":12}
    if period.upper() in quarter_map:
        df = df[df["date"].dt.month.isin(quarter_map[period.upper()])]
    elif period.lower() in month_map:
        df = df[df["date"].dt.month == month_map[period.lower()]]
    if df.empty:
        return f"No sales data found for period: {period}"
    top = df.groupby("product_id")["total"].sum().nlargest(3)
    lookup = products.set_index("product_id")["name"].to_dict()
    top_str = "\n".join(f"  - {lookup.get(p,p)}: ${r:,.2f}" for p,r in top.items())
    return (f"Sales Summary ({period}):\n"
            f"  Total Revenue:    ${df['total'].sum():,.2f}\n"
            f"  Total Units Sold: {df['quantity'].sum():,}\n"
            f"  Avg Order Value:  ${df['total'].mean():,.2f}\n"
            f"  Top 3 Products:\n{top_str}")

def _overdue_invoices(threshold_days: int = 0) -> str:
    _, invoices, customers, _ = load_data()
    today = pd.Timestamp.today().normalize()
    overdue = invoices[(invoices["status"]=="unpaid") & (invoices["due_date"]<today)].copy()
    overdue["days_overdue"] = (today - overdue["due_date"]).dt.days
    overdue = overdue[overdue["days_overdue"] > threshold_days]
    if overdue.empty:
        return "No overdue invoices found."
    lookup = customers.set_index("customer_id")["name"].to_dict()
    overdue["customer_name"] = overdue["customer_id"].map(lookup)
    lines = [f"Overdue Invoices — Total at risk: ${overdue['amount'].sum():,.2f}\n"]
    for _, r in overdue.sort_values("days_overdue", ascending=False).head(10).iterrows():
        lines.append(f"  [{r['invoice_id']}] {r['customer_name']} — ${r['amount']:,.2f} — {int(r['days_overdue'])} days overdue")
    return "\n".join(lines)

def _customer_analysis(top_n: int = 5) -> str:
    sales, _, customers, _ = load_data()
    today = pd.Timestamp.today().normalize()
    summary = pd.DataFrame({
        "revenue": sales.groupby("customer_id")["total"].sum(),
        "orders":  sales.groupby("customer_id")["order_id"].nunique(),
        "last_purchase": sales.groupby("customer_id")["date"].max(),
    }).reset_index()
    summary["name"] = summary["customer_id"].map(customers.set_index("customer_id")["name"].to_dict())
    summary["days_since"] = (today - summary["last_purchase"]).dt.days
    lines = [f"Top {top_n} Customers by Revenue:"]
    for _, r in summary.nlargest(top_n, "revenue").iterrows():
        lines.append(f"  {r['name']}: ${r['revenue']:,.2f} ({int(r['orders'])} orders, {int(r['days_since'])} days since last purchase)")
    churn = summary[summary["days_since"] > 90].sort_values("revenue", ascending=False).head(5)
    lines.append("\nChurn Risk (90+ days inactive):")
    if churn.empty:
        lines.append("  None — all customers active!")
    else:
        for _, r in churn.iterrows():
            lines.append(f"  {r['name']}: ${r['revenue']:,.2f} — {int(r['days_since'])} days inactive")
    return "\n".join(lines)

def _product_performance() -> str:
    sales, _, _, products = load_data()
    perf = sales.groupby("product_id").agg(revenue=("total","sum"), units=("quantity","sum")).reset_index()
    perf = perf.join(products.set_index("product_id")[["name","category","stock"]], on="product_id").sort_values("revenue", ascending=False)
    lines = ["Product Performance:\n"]
    for _, r in perf.iterrows():
        alert = " *** LOW STOCK ***" if r["stock"] < 10 else ""
        lines.append(f"  [{r['category']}] {r['name']}\n    Revenue: ${r['revenue']:,.2f} | Units: {int(r['units'])} | Stock: {int(r['stock'])}{alert}")
    return "\n".join(lines)

def _executive_report() -> str:
    sales, invoices, customers, products = load_data()
    today = pd.Timestamp.today().normalize()
    total_rev  = sales["total"].sum()
    this_month = sales[sales["date"].dt.month == today.month]["total"].sum()
    last_month = sales[sales["date"].dt.month == (today.month-1)]["total"].sum()
    mom = ((this_month - last_month) / last_month * 100) if last_month > 0 else 0
    overdue  = invoices[(invoices["status"]=="unpaid") & (invoices["due_date"]<today)]
    paid     = invoices[invoices["status"]=="paid"]
    col_rate = len(paid)/len(invoices)*100 if len(invoices) > 0 else 0
    active   = sales[sales["date"] >= today - pd.Timedelta(days=90)]["customer_id"].nunique()
    total_c  = customers.shape[0]
    low_s    = products[products["stock"] < 10]
    return f"""
══════════════════════════════════════════════
  EXECUTIVE BUSINESS REPORT — {today.strftime('%B %d, %Y')}
══════════════════════════════════════════════
REVENUE KPIs
  Total Revenue (YTD):     ${total_rev:>12,.2f}
  This Month:              ${this_month:>12,.2f}
  Last Month:              ${last_month:>12,.2f}
  MoM Growth:              {mom:>+11.1f}%
INVOICING
  Collection Rate:         {col_rate:>11.1f}%
  Overdue Invoices:        {len(overdue):>12,}
  Amount at Risk:          ${overdue['amount'].sum():>12,.2f}
CUSTOMERS
  Total / Active (90d):    {total_c} / {active}
  Retention Rate:          {active/total_c*100:>11.1f}%
ALERTS
  {'- ' + str(len(low_s)) + ' products LOW STOCK' if not low_s.empty else '- No stock alerts'}
  {'- ' + str(len(overdue)) + ' overdue invoices: $' + f"{overdue['amount'].sum():,.2f}" if not overdue.empty else '- No invoice alerts'}
RECOMMENDATIONS
  1. {'Collect overdue invoices: $' + f"{overdue['amount'].sum():,.2f}" if not overdue.empty else 'Invoicing healthy'}
  2. {'Restock: ' + ', '.join(low_s['name'].tolist()) if not low_s.empty else 'Inventory OK'}
  3. {'Revenue up MoM — scale winning channels' if mom > 0 else 'Revenue down — review pipeline'}
══════════════════════════════════════════════"""

# ── Tool registry ──────────────────────────────────────────────────────────────

TOOL_REGISTRY = {
    "get_sales_summary": lambda args: _sales_summary(args.get("period", "all")),
    "get_overdue_invoices": lambda args: _overdue_invoices(int(args.get("threshold_days", 0))),
    "get_customer_analysis": lambda args: _customer_analysis(int(args.get("top_n", 5))),
    "get_product_performance": lambda args: _product_performance(),
    "generate_executive_report": lambda args: _executive_report(),
}

TOOLS_SCHEMA = [
    {"type": "function", "function": {
        "name": "get_sales_summary",
        "description": "Returns sales summary. Period options: 'all', 'Q1', 'Q2', 'Q3', 'Q4', or month name like 'January'.",
        "parameters": {"type": "object", "properties": {"period": {"type": "string", "default": "all"}}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "get_overdue_invoices",
        "description": "Returns overdue unpaid invoices with customer names and days overdue.",
        "parameters": {"type": "object", "properties": {"threshold_days": {"type": "integer", "default": 0}}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "get_customer_analysis",
        "description": "Returns top customers by revenue and identifies churn risk (inactive 90+ days).",
        "parameters": {"type": "object", "properties": {"top_n": {"type": "integer", "default": 5}}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "get_product_performance",
        "description": "Returns product revenue, units sold, and low-stock alerts.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
    {"type": "function", "function": {
        "name": "generate_executive_report",
        "description": "Generates a full executive business report with KPIs, alerts, and recommendations. Use when user asks for a report or overview.",
        "parameters": {"type": "object", "properties": {}, "required": []},
    }},
]

SYSTEM_PROMPT = """You are an expert AI Business Analyst with access to real business data (sales, invoices, customers, products).

CRITICAL RULES:
1. Always call the appropriate tool(s) to get real data before answering.
2. After receiving tool results, include the ACTUAL DATA and NUMBERS in your response — never summarize without showing the real figures.
3. For executive reports, call generate_executive_report and show the full output verbatim, then add your analysis.
4. Format numbers with $ and commas. Be specific, not generic.
5. Respond in the same language as the user (Spanish or English)."""

# ── Agent loop (direct Groq SDK — no LangChain agent) ─────────────────────────

def run_agent(query: str, chat_history: list = None) -> str:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if chat_history:
        messages.extend(chat_history)
    messages.append({"role": "user", "content": query})

    import json
    tool_results = []

    for _ in range(10):  # max iterations
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0,
        )
        msg = response.choices[0].message

        # If no tool calls, return final answer — prepend raw tool output for reports
        if not msg.tool_calls:
            if tool_results:
                raw = "\n\n".join(tool_results)
                analysis = msg.content.replace("$", "\$") if msg.content else ""
                return f"{raw}\n\n---\n**Análisis:**\n{analysis}"
            return msg.content

        # Process tool calls
        messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": [
            {"id": tc.id, "type": "function", "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
            for tc in msg.tool_calls
        ]})

        for tc in msg.tool_calls:
            fn_name = tc.function.name
            fn_args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            result = TOOL_REGISTRY.get(fn_name, lambda a: "Tool not found")(fn_args)
            tool_results.append(result)
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})

    return "Max iterations reached without a final answer."

if __name__ == "__main__":
    print(run_agent("Generate an executive report"))
