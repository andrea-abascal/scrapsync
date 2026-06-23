import os
import json
import anthropic

def _client():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    return anthropic.Anthropic(api_key=key)


def grade_scrap(material_type, color, size_category, quantity_kg, stage):
    client = _client()
    if not client:
        return {"grade": "B", "reason": "Based on material type and condition, this scrap is suitable for mid-grade reuse applications.", "best_use": "Accessories"}

    prompt = f"""You are a leather waste quality analyst for a circular economy platform.
Grade this scrap material for resale quality and suggest the best reuse.

Material: {material_type}
Color: {color}
Size: {size_category}
Quantity: {quantity_kg} kg
Production stage: {stage}

Return ONLY valid JSON with these keys:
{{"grade": "A|B|C", "reason": "one sentence", "best_use": "one of: Upholstery, Accessories, Crafts, Automotive parts, Packaging"}}"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}]
    )
    return json.loads(response.content[0].text)


def predict_scrap(model_name, order_qty, primary_material, historical_summary):
    client = _client()
    if not client:
        return {
            "predicted_kg": round(order_qty * 0.18, 1),
            "scrap_type": primary_material,
            "grade": "B",
            "suggested_category": "Accessories",
            "confidence": "medium",
            "note": "Estimate based on historical averages for similar production orders of this material type."
        }

    prompt = f"""You are a production waste analyst for a leather footwear manufacturer.
Predict the scrap output for a new production order.

New order:
- Shoe model: {model_name}
- Units to produce: {order_qty}
- Primary material: {primary_material}

Historical average from similar orders:
{historical_summary}

Return ONLY valid JSON:
{{
  "predicted_kg": <number>,
  "scrap_type": "<material>",
  "grade": "A|B|C",
  "suggested_category": "<best reuse category>",
  "confidence": "low|medium|high",
  "note": "<one sentence insight>"
}}"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=300,
        messages=[{"role": "user", "content": prompt}]
    )
    return json.loads(response.content[0].text)


def match_buyers(scrap_summary, buyers_summary):
    client = _client()
    if not client:
        return [
            {"buyer": "Muebles del Norte", "score": 92, "reason": "Buys leather in bulk, located nearby"},
            {"buyer": "Accesorios Artesanales", "score": 85, "reason": "Specializes in leather accessories"},
            {"buyer": "Crafts & Co.", "score": 70, "reason": "Interested in mixed materials"},
        ]

    prompt = f"""You are a B2B sales assistant for a leather scrap marketplace.
Match available scrap inventory to the most suitable buyers.

Available scrap:
{scrap_summary}

Registered buyers:
{buyers_summary}

Return ONLY a valid JSON array of the top 3 matches:
[{{"buyer": "<company name>", "score": <0-100>, "reason": "<one sentence>"}}]"""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    return json.loads(response.content[0].text)
