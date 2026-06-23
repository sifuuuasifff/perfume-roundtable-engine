# Perfume Roundtable Engine

A full-stack AI application for designing luxury perfume concepts — from idea to exact formulation to supplier sourcing — with deep expertise in Saudi Arabia & GCC fragrance culture.

## Features

- **Expert Roundtable** — 10 AI specialist agents debate and refine your fragrance concept (Master Perfumer, Chemist, Cultural Strategist, etc.)
- **Exact Formulation** — Master Formulation Chemist provides ingredient percentages, grams, mixing protocol, maceration schedule, and safety procedures
- **GCC Supplier Directory** — Complete sourcing guide with real company names, locations, and contact strategies for Middle East fragrance markets
- **Mock Mode** — Test the entire flow instantly without an API key (free)
- **Real AI Mode** — GPT-4o generates unique, customized reports based on your brief (~$0.15–$0.30 per request)

## Live Demo

Mock Mode reports are realistic enough to demonstrate the full concept without cost.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| Frontend | React, Vite, TypeScript |
| AI | OpenAI GPT-4o (configurable) |
| Styling | Custom CSS (dark luxury theme) |

## Local Development

### Prerequisites
- Python 3.10+
- Node.js + npm

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Or use the start script (Windows)
```bash
start.bat
```

## Deployment

The app is configured for one-click deployment to **Render** (free tier).

1. Create a GitHub account and repo
2. Push this code to the repo
3. Create a free Render account
4. Connect your GitHub repo to Render
5. Set `OPENAI_API_KEY` in Render environment variables
6. Done — you get a permanent public URL

See `deploy-guide.md` for detailed instructions.

## Security Note

Never commit `.env` files with API keys. The `.gitignore` file excludes them automatically.

If deploying with a real API key, consider adding authentication to prevent unauthorized usage.

## Screenshots

The UI features a dark luxury theme with gold-on-black aesthetics, fitting the premium fragrance domain.

## License

MIT
