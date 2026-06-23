import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)

MATERIAL_TYPES = ["Leather", "Synthetic", "Rubber", "Fabric"]
COLORS = ["Black", "Brown", "Tan", "White", "Navy", "Red"]
STAGES = ["Cutting", "Stitching", "Finishing"]
GRADES = ["A", "B", "C"]
STATUSES = ["available", "reserved", "sold", "discarded"]
COMPANIES = ["Calzado León S.A.", "Manufacturas Monterrey", "Footwear Guadalajara"]
CITIES = ["León, GTO", "Monterrey, NL", "Guadalajara, JAL"]
BUYER_TYPES = ["Furniture", "Accessories", "Automotive", "Crafts"]


def generate_scrap_records(n=25):
    records = []
    now = datetime.now()
    for i in range(n):
        days_ago = random.randint(0, 90)
        status_weights = [0.5, 0.1, 0.3, 0.1]
        records.append({
            "id": f"SCR-{1000 + i}",
            "company": random.choice(COMPANIES),
            "city": random.choice(CITIES),
            "material_type": random.choice(MATERIAL_TYPES),
            "material_code": f"MAT-{random.randint(100,999)}",
            "order_number": f"ORD-{random.randint(1000,9999)}",
            "color": random.choice(COLORS),
            "size_category": random.choice(["Small", "Medium", "Large"]),
            "quantity_kg": round(random.uniform(5, 120), 1),
            "status": random.choices(STATUSES, weights=status_weights)[0],
            "production_stage": random.choice(STAGES),
            "ai_grade": random.choices(GRADES, weights=[0.3, 0.5, 0.2])[0],
            "ai_predicted_reuse": random.choice(["Upholstery", "Accessories", "Crafts", "Automotive parts"]),
            "tags": random.sample(["reusable", "high-quality", "bulk", "urgent", "certified"], k=random.randint(0, 2)),
            "created_at": (now - timedelta(days=days_ago)).strftime("%Y-%m-%d"),
            "photo_url": None,
        })
    return pd.DataFrame(records)


def generate_buyers(n=6):
    buyers = [
        {"id": "BUY-001", "name": "Carlos M.", "company": "Muebles del Norte", "type": "Furniture",
         "materials": ["Leather", "Fabric"], "city": "Monterrey, NL", "radius_km": 150},
        {"id": "BUY-002", "name": "Sofia R.", "company": "Accesorios Artesanales", "type": "Accessories",
         "materials": ["Leather", "Synthetic"], "city": "León, GTO", "radius_km": 80},
        {"id": "BUY-003", "name": "Diego P.", "company": "Auto Interior MX", "type": "Automotive",
         "materials": ["Leather", "Rubber"], "city": "Guadalajara, JAL", "radius_km": 200},
        {"id": "BUY-004", "name": "Lucia V.", "company": "Crafts & Co.", "type": "Crafts",
         "materials": ["Fabric", "Leather"], "city": "León, GTO", "radius_km": 50},
        {"id": "BUY-005", "name": "Roberto K.", "company": "Tapicería Moderna", "type": "Furniture",
         "materials": ["Leather"], "city": "Monterrey, NL", "radius_km": 100},
        {"id": "BUY-006", "name": "Mariana T.", "company": "Bolsas Artesanas", "type": "Accessories",
         "materials": ["Leather", "Synthetic"], "city": "Guadalajara, JAL", "radius_km": 120},
    ]
    return pd.DataFrame(buyers)


def generate_transactions():
    records = generate_scrap_records(25)
    sold = records[records["status"] == "sold"].copy()
    txns = []
    buyers = generate_buyers()
    for _, row in sold.iterrows():
        buyer = buyers.sample(1).iloc[0]
        txns.append({
            "scrap_id": row["id"],
            "material_type": row["material_type"],
            "quantity_kg": row["quantity_kg"],
            "buyer": buyer["company"],
            "price_per_kg": round(random.uniform(2, 15), 2),
            "date": row["created_at"],
            "outcome": "sold",
        })
    return pd.DataFrame(txns)


SCRAP_DF = generate_scrap_records(25)
BUYERS_DF = generate_buyers()
TRANSACTIONS_DF = generate_transactions()
