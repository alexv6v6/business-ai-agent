"""
Generate realistic sample business data for the AI Business Agent demo.
Run this once to create the CSV files in the data/ directory.
"""
import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

N_CUSTOMERS = 40
N_PRODUCTS  = 15
N_SALES     = 600
N_INVOICES  = 120
START_DATE  = datetime(2024, 1, 1)
END_DATE    = datetime(2024, 12, 31)

customer_names = [
    "Acme Corp", "TechNova SAS", "Bright Solutions", "Delta Logistics",
    "Sigma Analytics", "BlueWave Industries", "NorthStar Trading", "Apex Retail",
    "Meridian Group", "Orion Services", "Pacific Ventures", "Summit Enterprises",
    "Vertex Digital", "Global Link SA", "Horizon Consulting", "ClearPath Co",
    "Pinnacle Systems", "Sterling Associates", "Cascade Holdings", "Nexus Partners",
    "Falcon Distributors", "Aurora Technologies", "Metro Commerce", "Skyline Corp",
    "Quantum Dynamics", "Atlas Import Export", "Velox Logistics", "Prism Analytics",
    "Cobalt Industries", "Ember Solutions", "Granite Services", "Lynx Digital",
    "Nova Trading", "Osprey Group", "Radiant Consulting", "Titan Retail",
    "Umbra Systems", "Vantage Partners", "Willow Enterprises", "Zenith Holdings",
]

customers = pd.DataFrame({
    "customer_id": [f"CUST{str(i+1).zfill(3)}" for i in range(N_CUSTOMERS)],
    "name": customer_names[:N_CUSTOMERS],
    "segment": np.random.choice(["Enterprise", "SMB", "Startup"], N_CUSTOMERS, p=[0.25, 0.5, 0.25]),
    "city": np.random.choice(["Bogotá", "Medellín", "Cali", "Barranquilla", "Bucaramanga"], N_CUSTOMERS),
    "since_year": np.random.randint(2018, 2024, N_CUSTOMERS),
})

product_data = [
    ("PRD001", "Business Analytics Suite",   "Software",   1200.00),
    ("PRD002", "CRM Enterprise License",     "Software",    890.00),
    ("PRD003", "Cloud Storage Plan (1TB)",   "Cloud",       150.00),
    ("PRD004", "AI Chatbot Module",          "AI Tools",    450.00),
    ("PRD005", "Data Pipeline Connector",    "Integration", 320.00),
    ("PRD006", "Report Builder Pro",         "Software",    280.00),
    ("PRD007", "API Gateway Access",         "Cloud",       200.00),
    ("PRD008", "Security Audit Package",     "Services",    750.00),
    ("PRD009", "Training & Onboarding",      "Services",    500.00),
    ("PRD010", "Mobile App License",         "Software",    180.00),
    ("PRD011", "Advanced ML Models Pack",    "AI Tools",   1500.00),
    ("PRD012", "Email Automation Module",    "Integration", 220.00),
    ("PRD013", "Dashboard Template Bundle",  "Software",    120.00),
    ("PRD014", "Custom Integration Dev",     "Services",   2000.00),
    ("PRD015", "Priority Support Plan",      "Services",    400.00),
]

stocks = np.random.randint(2, 50, N_PRODUCTS)
products = pd.DataFrame(product_data, columns=["product_id", "name", "category", "price"])
products["stock"] = stocks

def random_date(start, end):
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))

customer_weights = np.random.exponential(1, N_CUSTOMERS)
customer_weights /= customer_weights.sum()
product_weights = np.random.exponential(1, N_PRODUCTS)
product_weights /= product_weights.sum()

sales_rows = []
for i in range(N_SALES):
    cust  = np.random.choice(customers["customer_id"], p=customer_weights)
    prod  = np.random.choice(products["product_id"], p=product_weights)
    price = float(products[products["product_id"] == prod]["price"].iloc[0])
    qty   = np.random.randint(1, 5)
    disc  = np.random.choice([0, 0, 0, 0.05, 0.10, 0.15], p=[0.5, 0.2, 0.1, 0.1, 0.06, 0.04])
    total = round(price * qty * (1 - disc), 2)
    sales_rows.append({
        "order_id": f"ORD{str(i+1).zfill(4)}", "date": random_date(START_DATE, END_DATE).strftime("%Y-%m-%d"),
        "customer_id": cust, "product_id": prod, "quantity": qty,
        "unit_price": price, "discount": disc, "total": total,
        "channel": np.random.choice(["Direct", "Partner", "Online"], p=[0.5, 0.3, 0.2]),
    })
sales = pd.DataFrame(sales_rows)

invoice_rows = []
for i in range(N_INVOICES):
    cust       = np.random.choice(customers["customer_id"], p=customer_weights)
    issue_date = random_date(START_DATE, END_DATE)
    due_date   = issue_date + timedelta(days=int(np.random.choice([30, 45, 60])))
    amount     = round(np.random.uniform(500, 8000), 2)
    is_past    = due_date < datetime.today()
    status     = np.random.choice(["paid","unpaid"], p=[0.78,0.22]) if is_past else np.random.choice(["paid","unpaid","pending"], p=[0.4,0.1,0.5])
    invoice_rows.append({
        "invoice_id": f"INV{str(i+1).zfill(4)}", "customer_id": cust,
        "issue_date": issue_date.strftime("%Y-%m-%d"), "due_date": due_date.strftime("%Y-%m-%d"),
        "amount": amount, "status": status,
    })
invoices = pd.DataFrame(invoice_rows)

customers.to_csv(os.path.join(OUTPUT_DIR, "customers.csv"), index=False)
products.to_csv(os.path.join(OUTPUT_DIR, "products.csv"), index=False)
sales.to_csv(os.path.join(OUTPUT_DIR, "sales.csv"), index=False)
invoices.to_csv(os.path.join(OUTPUT_DIR, "invoices.csv"), index=False)

print("✅ Sample data generated:")
print(f"   customers.csv  → {len(customers)} rows")
print(f"   products.csv   → {len(products)} rows")
print(f"   sales.csv      → {len(sales)} rows")
print(f"   invoices.csv   → {len(invoices)} rows")
