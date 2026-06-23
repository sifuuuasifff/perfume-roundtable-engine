# Perfume Roundtable Engine - Deployment Guide

## Option 1: Temporary Share (Laptop Must Stay On)

Use **ngrok** to get a public URL instantly:

```bash
# 1. Install ngrok
curl https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list && sudo apt update && sudo apt install ngrok

# 2. Start your app (both backend + frontend)
# Then run:
ngrok http 3000
```

You get a URL like `https://abc123.ngrok.io` to share. **Free, instant, but only works while your laptop is on.**

---

## Option 2: Deploy to Cloud (Live 24/7, FREE)

### Step 1: Create Free Accounts
- **Render.com** - https://render.com (free web services)
- **GitHub** - https://github.com (if you don't have one)

### Step 2: Upload Code to GitHub
1. Go to https://github.com/new
2. Name it `perfume-roundtable-engine`
3. Make it **Public** or **Private**
4. Follow the instructions to upload your code:

```bash
cd C:\Users\mohib\Documents\kimi\workspace\perfume-roundtable-app
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/perfume-roundtable-engine.git
git push -u origin main
```

### Step 3: Deploy to Render
1. Go to https://dashboard.render.com
2. Click **"New +"** → **"Web Service"**
3. Connect your GitHub account and select `perfume-roundtable-engine`
4. Fill in:
   - **Name**: `perfume-roundtable`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r backend/requirements.txt && cd frontend && npm install && npm run build && cp -r dist/* ../backend/static/`
   - **Start Command**: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free
5. Click **"Create Web Service"**

6. After deployment (5-10 minutes), add environment variables:
   - Click **"Environment"** tab
   - Add `OPENAI_API_KEY` = your key (starts with `sk-proj-...`)
   - Add `OPENAI_API_BASE` = `https://api.openai.com/v1`
   - Add `MODEL` = `gpt-4o`

7. Render gives you a permanent URL like `https://perfume-roundtable.onrender.com`

**This URL works 24/7 without your laptop.**

---

## Important Security Note

If you deploy with your OpenAI API key:
- Anyone who visits the site can use it and it will cost you money
- Consider keeping it as **Mock Mode only** for the demo
- Or add a simple password protection

---

## What Was Prepared for You

The code is already configured for deployment:
- Backend serves frontend static files from `/`
- API routes are prefixed with `/api`
- Frontend automatically uses relative URLs when deployed
- Frontend uses localhost URLs in development
- Build script copies frontend files to `backend/static/`
