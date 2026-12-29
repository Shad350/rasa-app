# ?? Rasa — Smart South Indian & Indian Culinary Companion

Rasa is an intelligent web application built for the global diaspora and modern home cooks. It features an offline food-science substitution matrix, climate-aware batter fermentation calculations, multi-dish 'SyncCook' thali synchronization, and an indexed vault of over 1,100+ regional recipes.

## ?? Key Features

1. **Diaspora Swap Matrix**: Food-science-backed ingredient substitutions for hard-to-find regional items (Tamarind, Sambar Onions, Curry Leaves, Drumstick, Fresh Coconut).
2. **Batter & Climate Lab**: Real-time fermentation calculator for Idli/Dosa batters with cold-climate hacks (Oven light, Instant Pot yogurt mode).
3. **SyncCook (Thali Coordinator)**: Interleaves prep and cooking steps across multiple burners and identifies shared batch-tempering (thalipu) opportunities.
4. **1,100+ Recipe Vault**: Indexed and searchable across Tamil Nadu, Kerala, Andhra, Chettinad, Karnataka, and pan-Indian culinary traditions.

## ??? Tech Stack

- **Backend**: Python 3.11+, FastAPI, SQLModel (SQLAlchemy + Pydantic)
- **Frontend**: Jinja2 Templates, HTMX, Tailwind CSS
- **Database**: SQLite (Local Dev) / PostgreSQL ready

## ?? Quickstart

\\\ash
# 1. Clone repository
git clone https://github.com/<your-username>/rasa-app.git
cd rasa-app

# 2. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Seed database (1,100+ recipes)
python populate_vault.py

# 5. Launch web server
python -m uvicorn app.main:app --reload
\\\

Visit \http://127.0.0.1:8000\ in your browser.
