# ScrapSync — MVP Build Plan

## Decision: Web App (Python + Streamlit)

**Why Streamlit over Next.js:**
- Pure Python — no JavaScript, no React, no frontend tooling
- Charts, forms, file upload, and AI calls all in one language you already know
- Deploy to Streamlit Community Cloud with one click from GitHub (free, instant public URL)
- Good enough for investor demos and user testing

---

## Stack

| Layer | Choice | Reason |
|---|---|---|
| Framework | Streamlit | Pure Python, fast to build, free hosting |
| Database | Supabase (PostgreSQL) | Free tier, Python client, file storage for photos |
| Auth | Streamlit built-in + st.session_state | Simple role switcher for demo; swap for Supabase Auth later |
| AI | Anthropic Python SDK (claude-sonnet-4-6) | Scrap grading, prediction, buyer matching |
| Charts | Plotly (via st.plotly_chart) | Interactive, looks professional |
| Image upload | Supabase Storage | Direct upload from st.file_uploader |
| Hosting | Streamlit Community Cloud | Free, connects to GitHub, live URL in 5 min |

---

## Hosting: Streamlit Community Cloud

**URL:** share.streamlit.io
**Cost:** Free forever
**Live URL format:** `scrapsync.streamlit.app`

### How to deploy (5 minutes)
1. Push code to a GitHub repo (public or private)
2. Go to share.streamlit.io → "New app"
3. Select repo + branch + `app.py` as the entry point
4. Add secrets (Supabase URL, Supabase key, Anthropic key) under **App Settings → Secrets**
5. Click Deploy → live public URL immediately

### Auto-redeploy
Every `git push` to the connected branch triggers an automatic redeploy. No manual steps.

### One limitation
App sleeps after ~15 min of no traffic. Wakes in ~30 seconds when someone opens the link. Fine for demos and investor walkthroughs — just open the link a moment before your meeting.

---

## Project Structure

```
scrapsync/
├── app.py                  # main entry point, navigation
├── pages/
│   ├── 1_Log_Scrap.py      # manufacturing worker flow
│   ├── 2_Dashboard.py      # inventory manager charts
│   ├── 3_Sustainability.py # ESR dashboard + export
│   ├── 4_Predict.py        # AI production prediction
│   ├── 5_Marketplace.py    # buyer browse + filter
│   ├── 6_Alerts.py         # buyer alert settings
│   └── 7_Sales.py          # sales recommendations
├── lib/
│   ├── supabase_client.py  # Supabase connection + queries
│   ├── claude_client.py    # Anthropic API calls
│   └── utils.py            # distance calc, helpers
├── assets/
│   └── logo.png
├── requirements.txt
├── .env                    # local secrets (never commit)
└── .streamlit/
    └── config.toml         # theme colors (ScrapSync brand)
```

---

## Database Schema (Supabase)

```sql
-- Companies (leather footwear manufacturers)
CREATE TABLE companies (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  location_lat FLOAT,
  location_lng FLOAT,
  address TEXT
);

-- Scrap records (core entity)
CREATE TABLE scrap_records (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id UUID REFERENCES companies(id),
  created_by TEXT,
  material_type TEXT,        -- leather | synthetic | rubber | fabric
  material_code TEXT,        -- internal SKU
  order_number TEXT,
  color TEXT,
  size_category TEXT,        -- small | medium | large
  quantity_kg FLOAT,
  status TEXT DEFAULT 'available', -- available | reserved | sold | discarded
  photo_url TEXT,
  production_stage TEXT,     -- cutting | stitching | finishing
  ai_grade TEXT,             -- A | B | C (set by Claude)
  ai_predicted_reuse TEXT,   -- upholstery | accessories | crafts | etc.
  tags TEXT[],
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Buyer profiles
CREATE TABLE buyer_profiles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT,
  company_name TEXT,
  activity_type TEXT,        -- furniture | accessories | automotive | crafts
  interested_materials TEXT[],
  location_lat FLOAT,
  location_lng FLOAT,
  radius_km FLOAT DEFAULT 100
);

-- Buyer alerts
CREATE TABLE buyer_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  buyer_id UUID REFERENCES buyer_profiles(id),
  material_type TEXT,
  min_quantity_kg FLOAT,
  max_distance_km FLOAT,
  active BOOLEAN DEFAULT true
);

-- Transactions
CREATE TABLE transactions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  scrap_record_id UUID REFERENCES scrap_records(id),
  buyer_id UUID REFERENCES buyer_profiles(id),
  status TEXT DEFAULT 'pending',
  price_per_kg FLOAT,
  created_at TIMESTAMPTZ DEFAULT now()
);
```

---

## Pages & Features

### `app.py` — Home + Role Selector
- ScrapSync logo + tagline
- Role selector: Manufacturing Worker / Inventory Manager / Buyer
- Stores role in `st.session_state.role`
- Sidebar navigation filtered by role

---

### `pages/1_Log_Scrap.py` — Manufacturing Worker

**User stories:** simple form, photo upload, guided checklist

```python
# Step 1: Material Info
material_type = st.selectbox("Material Type", ["Leather", "Synthetic", "Rubber", "Fabric"])
material_code = st.text_input("Material Code")
order_number  = st.text_input("Order Number")

# Step 2: Photo
photo = st.file_uploader("Upload Scrap Photo", type=["jpg", "png"])

# Step 3: Quantity + Stage
quantity_kg = st.number_input("Quantity (kg)")
stage = st.selectbox("Production Stage", ["Cutting", "Stitching", "Finishing"])

# On submit → upload photo to Supabase Storage → insert record → Claude grades it
```

Progress bar across 3 steps, required field validation, success confirmation.

---

### `pages/2_Dashboard.py` — Inventory Manager

**User stories:** material summary, graphs, tags, production stage tracking

- **KPI cards:** total scrap logged this month / kg available / kg sold / kg discarded
- **Bar chart:** kg by material type (Plotly)
- **Pie chart:** status breakdown (available / sold / discarded)
- **Line chart:** weekly waste trend
- **Table:** all records with tag filter + status filter
- **Tag editor:** click record → add/remove tags

---

### `pages/3_Sustainability.py` — Sustainability Manager

**User stories:** circular economy dashboard, ESR evidence export

- **Area chart:** reused + sold vs discarded over time
- **Metric:** % circularity rate (sold+reused / total)
- **Transaction history table:** date, material, kg, buyer, outcome
- **Export button:** `st.download_button` → generates CSV for ESR certification

---

### `pages/4_Predict.py` — AI Production Intelligence

**User stories:** log new shoe order → AI predicts scrap type and amount

```python
model_name   = st.text_input("Shoe Model Name")
order_qty    = st.number_input("Units to Produce")
material     = st.selectbox("Primary Material", [...])

if st.button("Predict Scrap"):
    # fetch last 20 similar records from Supabase
    # send to Claude with structured prompt
    # display: predicted kg, type, grade, suggested buyer category
```

Shows confidence level, historical comparison, suggested next action.

---

### `pages/5_Marketplace.py` — Industrial Buyer

**User stories:** browse inventory, filter by leather type / quantity / distance

- **Sidebar filters:** material type, min/max kg, max distance (km), ai_grade
- **Card grid:** photo thumbnail, material, grade badge, kg, city, distance
- **"Express Interest" button:** logs inquiry to transactions table
- Distance calculated from buyer's registered location (set in profile)

---

### `pages/6_Alerts.py` — Recurring Buyer

**User stories:** set alert when frequently-purchased material becomes available

- Form: material type + min kg + max distance
- Saves to `buyer_alerts` table
- **Check alerts button** (or auto-check on app load): queries for matching available records
- Shows matched listings inline + highlights new ones

---

### `pages/7_Sales.py` — Sales Enabler

**User stories:** recommendations of which buyers to contact for unsold scrap

- Loads all `available` scrap + all buyer profiles
- Sends to Claude: "match these scraps to these buyer profiles"
- Returns top 3 buyer recommendations per scrap batch with reasoning
- Displayed as ranked list with match score

---

## AI Integration (`lib/claude_client.py`)

```python
import anthropic

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

def grade_scrap(material_type, color, size, photo_description):
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=256,
        messages=[{
            "role": "user",
            "content": f"""Grade this leather scrap for resale quality.
Material: {material_type}, Color: {color}, Size: {size}
Description: {photo_description}
Return JSON: {{"grade": "A|B|C", "reason": "...", "best_use": "..."}}"""
        }]
    )
    return json.loads(response.content[0].text)

def predict_scrap(order_details, historical_records):
    # returns predicted kg, type, recommended resale category

def match_buyers(scrap_records, buyer_profiles):
    # returns ranked buyer recommendations
```

---

## `.streamlit/config.toml` — Brand Colors

```toml
[theme]
primaryColor = "#2E7D32"       # dark green (circular economy)
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F1F8E9"
textColor = "#1A237E"          # dark navy (matches slides)
font = "sans serif"
```

---

## `requirements.txt`

```
streamlit>=1.35.0
supabase>=2.0.0
anthropic>=0.28.0
plotly>=5.20.0
pandas>=2.0.0
python-dotenv>=1.0.0
Pillow>=10.0.0
```

---

## Seed Data (for demo)

Run once to populate realistic data:

```python
# seed.py
# Inserts:
# - 3 manufacturer companies (Monterrey, León, Guadalajara)
# - 20 scrap records across materials / stages / grades
# - 5 buyer profiles (furniture, accessories, automotive, crafts)
# - 8 past transactions for sustainability chart trends
```

---

## Python Environment

Always use a virtual environment — never install packages globally.

```bash
python -m venv .venv
source .venv/bin/activate      # Mac/Linux
pip install -r requirements.txt
```

Add `.venv/` to `.gitignore` — never commit it.

---

## Build Order (3 Days to Live URL)

```
Day 1
  ✓ Init repo + requirements.txt
  ✓ Supabase project: create tables, run migration SQL
  ✓ app.py with role selector + sidebar nav
  ✓ Push to GitHub → connect Streamlit Community Cloud → LIVE URL

Day 2
  ✓ pages/1_Log_Scrap.py (form + photo upload + Supabase insert)
  ✓ lib/claude_client.py (grading call)
  ✓ pages/2_Dashboard.py (charts + table)
  ✓ Run seed.py so dashboard has data

Day 3
  ✓ pages/3_Sustainability.py (ESR export)
  ✓ pages/4_Predict.py (AI prediction)
  ✓ pages/5_Marketplace.py (buyer browse + filters)
  ✓ pages/6_Alerts.py + pages/7_Sales.py
  ✓ Polish theme + demo walkthrough test
```

---

## Environment Variables

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
ANTHROPIC_API_KEY=sk-ant-...
```

On Streamlit Community Cloud: add these under **App Settings → Secrets** (no `.env` file needed in production).

---

## Demo Walkthrough

1. Open app → select **Manufacturing Worker** → log scrap with photo → Claude grades it A/B/C
2. Switch to **Inventory Manager** → see new record in charts + add a tag
3. Click **Sustainability** → view circularity rate + download ESR CSV
4. Click **Predict** → enter new shoe order → AI shows expected scrap output
5. Switch to **Buyer** → Marketplace shows the new listing → filter by distance
6. Set an alert → matches appear instantly
7. **Sales** tab → Claude recommends which buyers to call for current inventory

---

## Cost

| Service | Cost |
|---|---|
| Streamlit Community Cloud | Free |
| Supabase | Free (500MB DB, 1GB storage) |
| Anthropic API | ~$0.02–0.10 per demo session |
| **Total** | **~$0** |
