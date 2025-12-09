# 🛰️ Military OSINT Platform - Quick Start (5 Minutes)

## ⚡ Fastest Way to Get Started

### Option 1: Deploy Immediately (No Local Setup)

1. **Clone/Download Files**
   - `app.py` (backend)
   - `requirements.txt` 
   - `Procfile`
   - `osint_platform.html` (frontend)

2. **Create GitHub Repository**
   ```bash
   git init
   echo ".env" > .gitignore
   git add .
   git commit -m "OSINT Platform"
   git push -u origin main
   ```

3. **Deploy to Railway (1 Click)**
   - Go to railway.app
   - Click "Deploy from GitHub"
   - Select repo → Authorize
   - Railway auto-configures
   - Add `OPENAI_API_KEY` in Variables
   - Deploy ✅

4. **Update Frontend**
   - Copy your Railway URL (e.g., `https://military-osint-xyz.railway.app`)
   - Replace `http://localhost:5000` in `osint_platform.html` line 517
   - Save & Open in browser ✅

**Total Time: ~5 minutes**

---

### Option 2: Test Locally First

```bash
# 1. Install Python 3.8+

# 2. Create folder & navigate
mkdir osint-platform && cd osint-platform

# 3. Create virtual environment
python -m venv venv

# 4. Activate (Mac/Linux)
source venv/bin/activate
# OR Windows
venv\Scripts\activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Set API key
export OPENAI_API_KEY="sk-your-key-here"

# 7. Run backend
python app.py

# 8. Open browser
# Navigate to osint_platform.html locally
# Backend URL: http://localhost:5000
```

**Total Time: ~10 minutes**

---

## 🎯 Using the Platform

### Step 1: Configure
```
Target Country:     India
Platform:           Twitter (X)
Time Range:         Last 7 Days
Profiles:           @GajrajCorps_IA
                    @IndianArmy
                    @MilitaryNews_India
```

### Step 2: Click "INITIATE INTELLIGENCE GATHERING"

### Step 3: Review Report
- ✅ Executive Summary
- ✅ Military Developments
- ✅ Country Implications
- ✅ Threat Assessment (CRITICAL/HIGH/MEDIUM/LOW)
- ✅ Strategic Significance
- ✅ Source Credibility
- ✅ Original Posts

---

## 🔑 API Keys Needed

### OpenAI API Key
1. Go to **openai.com/api**
2. Sign up → Create API key
3. Costs: ~$0.15 per analysis (very cheap)
4. Copy key: `sk-...`

---

## 📋 File Checklist

- [ ] `app.py` - Flask backend
- [ ] `requirements.txt` - Python packages
- [ ] `Procfile` - Railway config
- [ ] `.gitignore` - Hide .env
- [ ] `osint_platform.html` - Frontend UI
- [ ] `.env` - Local testing only (OPENAI_API_KEY)
- [ ] `README.md` - Project docs

---

## 🚀 Next Steps

1. **Deploy to Railway** (free, scalable)
2. **Add More Countries** (edit MILITARY_REGIONS in app.py)
3. **Customize Analysis** (modify AI prompt in analyze_for_military_osint)
4. **Export Reports** (add CSV/PDF export button)
5. **Database** (store historical analysis)

---

## 🆘 Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| "Backend not found" | Update backend URL in HTML |
| "No posts found" | Check account exists, try longer time range |
| "OpenAI error" | Verify API key, check quota |
| "CORS error" | Flask-CORS already enabled |
| "Weibo scraping fails" | Use Twitter fallback (Weibo more restricted) |

---

## 💡 Pro Tips

✅ Use **verified military/defense accounts** for accuracy  
✅ **Analyze 7 days** for better pattern detection  
✅ Check **threat level** first (CRITICAL alerts)  
✅ Review **source credibility** for reliability  
✅ Compare **multiple sources** for validation  

---

## 📞 Support

- GitHub Issues: Create issue with error logs
- Railway Logs: Check "Logs" tab in dashboard
- OpenAI Status: openai.com/status

---

**Ready to launch?** Follow Option 1 for instant deployment! 🚀

