# 🛰️ Military OSINT Intelligence Platform

**Professional-grade Open Source Intelligence (OSINT) gathering and analysis system for military and geopolitical intelligence collection.**

## 📋 Overview

Military OSINT Intelligence Platform is a sophisticated intelligence gathering tool designed to:

- ✅ **Aggregate Intelligence**: Collect posts from Twitter/X and Weibo in real-time
- ✅ **Country-Centric Analysis**: Filter intelligence by target country (11 major countries)
- ✅ **AI-Powered Assessment**: Analyze content using OpenAI GPT-4o-mini
- ✅ **Threat Assessment**: Automatic threat level classification (CRITICAL/HIGH/MEDIUM/LOW)
- ✅ **Structured Reports**: Generate professional intelligence reports with:
  - Executive Summary
  - Military Developments
  - Country Implications
  - Strategic Significance
  - Source Credibility Assessment
- ✅ **Multi-Profile Batch Processing**: Analyze multiple intelligence sources simultaneously
- ✅ **Time-Range Analysis**: 1-day, 3-day, or 7-day intelligence windows

---

## 🚀 Quick Start (5 Minutes)

### Deployment Options

#### **Option 1: Railway.app (Recommended - Free & Instant)**

```bash
# 1. Push to GitHub
git init
git add .
git commit -m "OSINT Platform"
git push -u origin main

# 2. Go to railway.app → New Project → Deploy from GitHub
# 3. Select repo → Railway auto-configures Flask
# 4. Add environment variable: OPENAI_API_KEY=sk-your-key
# 5. Deploy → Get URL
# 6. Update osint_platform.html backend URL
# Done! ✅
```

#### **Option 2: Local Testing**

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# OR venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY="sk-your-key"

# Run server
python app.py

# Open browser → osint_platform.html
# Backend URL: http://localhost:5000
```

---

## 📦 Project Structure

```
military-osint-platform/
├── app.py                    # Flask backend (complete)
├── requirements.txt          # Python dependencies
├── Procfile                  # Railway configuration
├── .env                      # Environment variables (local only)
├── .gitignore               # Hide sensitive files
├── osint_platform.html      # Frontend UI
├── deployment_guide.md      # Complete deployment instructions
├── quick_start.md           # 5-minute quick start
└── README.md                # This file
```

---

## 🔧 Key Components

### Backend (Flask + Python)

**Core Features:**
- Multi-platform data collection (Twitter/X, Weibo)
- Country-based keyword filtering
- OpenAI GPT-4o-mini integration
- Structured JSON analysis output
- Error handling & logging
- CORS support for frontend

**Key Functions:**
- `get_twitter_posts()` - Scrape Twitter using snscrape
- `get_weibo_posts()` - Scrape Weibo using weibo-scraper
- `filter_posts_by_country()` - Country-specific filtering
- `analyze_for_military_osint()` - AI-powered intelligence analysis

### Frontend (HTML/CSS/JavaScript)

**Military-Themed UI Features:**
- Dark theme with tactical aesthetics
- Real-time form validation
- Loading indicators
- Structured report display
- Threat level color coding
- Responsive design (mobile-friendly)

**User Controls:**
- Target country selector (11 countries)
- Platform selection (Twitter/Weibo)
- Time range picker (1/3/7 days)
- Multi-profile batch input
- Clear results button
- Backend URL configuration

---

## 🌍 Supported Countries

| Country | Keywords |
|---------|----------|
| **India** | India, Indo-Pacific, LAC, LoC, Kashmir, Navy, Army |
| **China** | China, PLA, Taiwan, South China Sea, PLASSF |
| **Pakistan** | Pakistan, PAF, Islamabad, Khyber, Balochistan |
| **Russia** | Russia, Putin, Ukraine, Arctic, Kremlin, FSB |
| **US** | USA, Pentagon, NATO, CENTCOM, INDO-PACOM |
| **UK** | Britain, London, GCHQ, MI6, RAF, SAS |
| **Japan** | Japan, Tokyo, JSDF, Self-Defense Force |
| **South Korea** | Korea, Seoul, DMZ, K-Army, North Korea |
| **Israel** | Israel, IDF, Gaza, West Bank, Mossad |
| **Iran** | Iran, Tehran, IRGC, Strait of Hormuz |
| **EU** | Europe, NATO, Brussels, Schengen |

**Customize in `app.py`:**
```python
MILITARY_REGIONS = {
    'YourCountry': ['keyword1', 'keyword2', ...]
}
```

---

## 📊 Analysis Output Format

```json
{
  "executive_summary": "Brief overview of intelligence",
  "major_findings": {
    "military_developments": [
      "Development 1",
      "Development 2",
      "Development 3"
    ],
    "country_implications": [
      "Implication for target country",
      "Strategic impact",
      "Tactical significance"
    ],
    "threat_assessment": {
      "level": "CRITICAL|HIGH|MEDIUM|LOW",
      "rationale": "Explanation of threat level"
    },
    "strategic_significance": "Geopolitical and strategic context",
    "source_credibility": "Source reliability assessment"
  }
}
```

---

## 🔐 API Endpoints

### Health Check
```
GET /health
Response: {"status": "ok", "timestamp": "2025-12-09T10:26:00"}
```

### OSINT Analysis (Main)
```
POST /api/osint/analyze
Content-Type: application/json

Request Body:
{
  "country": "India",
  "platform": "twitter",
  "profiles": ["@GajrajCorps_IA", "@IndianArmy"],
  "time_range_days": 7
}

Response: 
{
  "country": "India",
  "platform": "twitter",
  "time_range_days": 7,
  "total_posts_analyzed": 42,
  "timestamp": "2025-12-09T10:26:00",
  "results": [
    {
      "profile": "@GajrajCorps_IA",
      "posts_count": 25,
      "relevant_posts_count": 8,
      "posts": [...],
      "analysis": {...}
    }
  ]
}
```

### Get Available Countries
```
GET /api/countries
Response: {"countries": ["India", "China", "Pakistan", ...]}
```

---

## 🔑 Environment Variables

### Required
- `OPENAI_API_KEY` - OpenAI API key (get from https://platform.openai.com/api-keys)

### Optional
- `DEBUG` - Set to `True` for development mode (default: `False`)
- `PORT` - Server port (default: `5000`)

---

## 📝 Recommended Intelligence Sources

### Indian Military
- `@GajrajCorps_IA` - Gajraj Corps (Eastern Command)
- `@IndianArmy` - Official Indian Army account
- `@indiannavy` - Indian Navy
- `@IAF_MCC` - Indian Air Force

### International Defense
- `@DefenseNews` - Defense News magazine
- `@MilitaryTimes` - Military Times
- `@DeptDefense` - US Department of Defense

### Chinese Sources
- Official PLA accounts on Weibo
- State media accounts

---

## 🛡️ Security & Best Practices

### Backend Security
- ✅ API keys stored server-side (never exposed to frontend)
- ✅ CORS configured for legitimate requests
- ✅ Input validation on all endpoints
- ✅ Error handling without leaking sensitive info
- ✅ Logging for debugging & audit trail

### Deployment Security
- ✅ Use HTTPS in production (Railway provides SSL)
- ✅ Never commit `.env` files to GitHub
- ✅ Use Railway's environment variables for secrets
- ✅ Keep dependencies updated
- ✅ Monitor API usage & costs

### Data Privacy
- ✅ No data logging or permanent storage
- ✅ Analysis performed on-demand
- ✅ Public data sources only (Twitter/Weibo)
- ✅ Complies with source terms of service

---

## 💰 Cost Estimation

| Component | Cost |
|-----------|------|
| Railway Hosting | Free (generous free tier) |
| OpenAI API | ~$0.15-0.30 per analysis |
| Twitter API | Free (snscrape) |
| Weibo Scraping | Free (weibo-scraper) |
| **Monthly (approx)** | **$5-15** (500+ analyses) |

---

## 🚨 Troubleshooting

### "Backend not found" Error
- Check backend URL in frontend matches Railway URL
- Verify backend is deployed and running
- Check Railway logs for errors

### "No posts found"
- Verify account exists and is public
- Try longer time range (7 days instead of 1)
- Check country keywords match post content

### "OpenAI API error"
- Verify API key is valid
- Check API quota at https://platform.openai.com/account/usage/overview
- Ensure account has access to gpt-4o-mini

### "Weibo scraping fails"
- Weibo has stricter scraping restrictions
- Falls back gracefully with error message
- Use Twitter/X as primary source

### "CORS error"
- Flask-CORS is already enabled
- Verify frontend URL matches CORS settings
- Check browser console for exact error

---

## 📚 Documentation

- **deployment_guide.md** - Complete step-by-step deployment instructions
- **quick_start.md** - 5-minute quick start guide
- **README.md** - This file (project overview)

---

## 🔄 Workflow Example

1. **Select Target**: India
2. **Choose Platform**: Twitter/X
3. **Set Time Range**: 7 days
4. **Input Sources**:
   ```
   @GajrajCorps_IA
   @IndianArmy
   @IndianNavy
   ```
5. **Click "INITIATE INTELLIGENCE GATHERING"**
6. **System**:
   - Fetches tweets from each account
   - Filters for India-related content
   - Analyzes with OpenAI
   - Generates threat assessment
   - Displays structured report
7. **Review Report**:
   - Executive summary
   - Military developments
   - Implications for India
   - Threat level: CRITICAL/HIGH/MEDIUM/LOW
   - Strategic context
   - Source reliability

---

## 🎯 Advanced Usage

### Add Custom Countries
Edit `app.py`:
```python
MILITARY_REGIONS = {
    'Bangladesh': ['Bangladesh', 'Dhaka', 'Bengali', 'Military'],
    'Myanmar': ['Myanmar', 'Rangoon', 'ASEAN', 'Regional'],
}
```

### Modify Analysis Prompt
Edit `analyze_for_military_osint()` function in `app.py` to change intelligence focus areas.

### Integrate Database
Add PostgreSQL/MongoDB integration to store historical analysis for trend tracking.

### Real-Time Alerts
Implement webhook notifications for CRITICAL threat assessments.

### Export Reports
Add PDF/CSV export functionality using `reportlab` or similar libraries.

---

## 🤝 Contributing

This is an educational OSINT tool. For improvements:
1. Fork repository
2. Create feature branch
3. Submit pull request with documentation

---

## ⚖️ Legal & Ethical Notice

This tool is designed for **authorized OSINT analysis only**. Users must:

- ✅ Comply with applicable laws and regulations
- ✅ Respect terms of service of data sources
- ✅ Use only publicly available information
- ✅ Follow responsible disclosure practices
- ✅ Maintain operational security
- ✅ Document analysis methodology

**Disclaimer**: This tool is provided "as-is" for educational and authorized intelligence purposes. Users are solely responsible for compliance with applicable laws and ethical standards.

---

## 📞 Support

### Resources
- [Railway Documentation](https://docs.railway.app)
- [Flask Documentation](https://flask.palletsprojects.com)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [snscrape GitHub](https://github.com/JustAnotherArchivist/snscrape)

### Debugging
- Check Railway logs: **Settings → Logs**
- Check OpenAI usage: **https://platform.openai.com/account/usage**
- Enable debug mode: Set `DEBUG=True` in `.env`

---

## 📄 License

Educational OSINT tool - Use responsibly and legally.

---

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Status**: Production Ready ✅

