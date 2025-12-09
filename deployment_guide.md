# Military OSINT Intelligence Platform - Complete Deployment Guide

## 📋 Project Overview

**Military OSINT Intelligence Platform** is a professional-grade open-source intelligence gathering and analysis system designed to:
- Aggregate intelligence from Twitter/X and Weibo
- Filter posts by target country/region
- Analyze content using AI for military and geopolitical significance
- Generate structured intelligence reports with threat assessments

---

## 🚀 Deployment Architecture

### Backend Stack
- **Framework**: Flask (Python)
- **Data Collection**: snscrape (Twitter), weibo-scraper (Weibo)
- **AI Analysis**: OpenAI GPT-4o-mini
- **Server**: Gunicorn + Railway.app (free hosting)

### Frontend
- Single HTML file with modern military-themed UI
- Works in any browser (Chrome, Firefox, Safari, Edge)
- Responsive design for desktop and mobile

---

## 📦 Complete File Structure

```
military-osint-platform/
├── app.py                 # Flask backend (see code below)
├── requirements.txt       # Python dependencies
├── Procfile               # Railway deployment config
├── .env                   # Environment variables (local only)
├── osint_platform.html    # Frontend UI
└── README.md              # Documentation
```

---

## 🔧 Backend Setup (Flask)

### Step 1: Create `app.py`

```python
from flask import Flask, jsonify, request
from flask_cors import CORS
import snscrape.modules.twitter as sntwitter
from openai import OpenAI
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging
import json

load_dotenv()

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not set in environment variables")

client = OpenAI(api_key=OPENAI_API_KEY)

# Military OSINT relevant countries and regions
MILITARY_REGIONS = {
    'India': ['India', 'Indian', 'Indo-Pacific', 'South Asia', 'LAC', 'LoC'],
    'China': ['China', 'PLA', 'Xi Jinping', 'CCP', 'Beijing'],
    'Pakistan': ['Pakistan', 'Islamabad', 'Pakistani', 'PAF'],
    'Russia': ['Russia', 'Putin', 'Moscow', 'Russian', 'Kremlin'],
    'US': ['USA', 'United States', 'Pentagon', 'Washington', 'American'],
    'UK': ['Britain', 'UK', 'United Kingdom', 'London', 'GCHQ'],
    'Japan': ['Japan', 'Tokyo', 'Japanese', 'JSDF'],
    'South Korea': ['Korea', 'Seoul', 'South Korean', 'K-Army'],
    'Israel': ['Israel', 'Tel Aviv', 'Israeli', 'IDF'],
    'Iran': ['Iran', 'Tehran', 'Iranian', 'IRGC'],
    'EU': ['Europe', 'European', 'NATO', 'Brussels'],
}

def parse_profile_handle(profile_input):
    """Extract handle from URL or return as-is"""
    profile_input = profile_input.strip().lstrip('@')
    
    if 'weibo.com' in profile_input:
        import re
        match = re.search(r'weibo\.com/([^/?]+)', profile_input)
        if match:
            return match.group(1)
    
    if 'twitter.com' in profile_input or 'x.com' in profile_input:
        import re
        match = re.search(r'(?:twitter\.com|x\.com)/([^/?]+)', profile_input)
        if match:
            return match.group(1)
    
    return profile_input

def filter_posts_by_country(posts, country):
    """Filter posts relevant to specified country"""
    keywords = MILITARY_REGIONS.get(country, [country])
    filtered = []
    
    for post in posts:
        text_lower = post['text'].lower()
        if any(keyword.lower() in text_lower for keyword in keywords):
            filtered.append(post)
    
    return filtered

def get_twitter_posts(handle, days=7):
    """Fetch tweets from Twitter using snscrape"""
    posts = []
    cutoff_date = datetime.now() - timedelta(days=days)
    
    try:
        for i, tweet in enumerate(sntwitter.TwitterUserScraper(handle).get_items()):
            if tweet.date and tweet.date.replace(tzinfo=None) < cutoff_date:
                break
            
            if tweet.date and tweet.date.replace(tzinfo=None) >= cutoff_date:
                posts.append({
                    'text': tweet.content,
                    'date': tweet.date.isoformat() if tweet.date else None,
                    'url': tweet.url if hasattr(tweet, 'url') else None
                })
            
            if i >= 100:
                break
        
        return posts
    except Exception as e:
        raise Exception(f"Error fetching Twitter posts: {str(e)}")

def get_weibo_posts(handle, days=7):
    """Fetch posts from Weibo"""
    posts = []
    cutoff_date = datetime.now() - timedelta(days=days)
    
    try:
        from weibo_scraper import get_weibo_tweets_by_name
        
        for i, tweet in enumerate(get_weibo_tweets_by_name(name=handle, pages=2)):
            if hasattr(tweet, 'mblog') and hasattr(tweet.mblog, 'text'):
                text = tweet.mblog.text
                post_date = getattr(tweet.mblog, 'created_at', None)
                
                if post_date:
                    try:
                        post_dt = datetime.strptime(post_date, '%a %b %d %H:%M:%S %z %Y') if isinstance(post_date, str) else post_date
                    except:
                        post_dt = datetime.now()
                    
                    if post_dt.replace(tzinfo=None) >= cutoff_date:
                        posts.append({
                            'text': text,
                            'date': post_dt.isoformat(),
                            'url': None
                        })
            
            if i >= 30:
                break
        
        return posts
    except Exception as e:
        logging.warning(f"Weibo scraping: {str(e)}")
        return []

def analyze_for_military_osint(profile, posts, country, platform):
    """Military OSINT analysis with structured output"""
    if not posts:
        return None
    
    posts_text = "\n\n".join([f"Post {i+1} ({p['date']}): {p['text']}" for i, p in enumerate(posts)])
    platform_name = "Twitter/X" if platform == "twitter" else "Weibo"
    
    analysis_prompt = f"""You are a military intelligence analyst specializing in OSINT (Open Source Intelligence) analysis.

Analyze these {len(posts)} posts from @{profile} on {platform_name} specifically for intelligence related to {country}.

Focus on:
1. Military/Defense developments
2. Strategic implications for {country}
3. Geopolitical significance
4. Source credibility

Provide structured JSON output with this exact format (NO markdown, pure JSON):
{{
  "executive_summary": "1-2 sentence overview of key intelligence",
  "major_findings": {{
    "military_developments": [
      "Development 1 with context",
      "Development 2 with context"
    ],
    "country_implications": [
      "Implication 1 for {country}",
      "Implication 2 for {country}"
    ],
    "threat_assessment": {{
      "level": "LOW/MEDIUM/HIGH/CRITICAL",
      "rationale": "Brief explanation"
    }},
    "strategic_significance": "Assessment of geopolitical importance",
    "source_credibility": "Assessment of source reliability based on account profile"
  }}
}}

Posts to analyze:
{posts_text}

Return ONLY the JSON, no other text."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": analysis_prompt
                }
            ],
            temperature=0.5,
            max_tokens=1000
        )
        
        analysis_text = response.choices[0].message.content.strip()
        
        try:
            analysis_json = json.loads(analysis_text)
            return analysis_json
        except json.JSONDecodeError:
            return {
                "executive_summary": analysis_text[:200],
                "major_findings": {
                    "military_developments": [analysis_text],
                    "country_implications": [],
                    "threat_assessment": {
                        "level": "UNASSESSED",
                        "rationale": "Could not parse structured response"
                    },
                    "strategic_significance": "",
                    "source_credibility": "Unknown"
                }
            }
    except Exception as e:
        raise Exception(f"Error with OpenAI analysis: {str(e)}")

@app.route('/api/osint/analyze', methods=['POST'])
def osint_analyze():
    """Military OSINT analysis endpoint"""
    try:
        data = request.get_json()
        platform = data.get('platform', 'twitter').lower()
        country = data.get('country', '')
        profiles = data.get('profiles', [])
        time_range_days = data.get('time_range_days', 7)
        
        if not country or not country.strip():
            return jsonify({"error": "Country is required for OSINT analysis"}), 400
        
        if not profiles or not isinstance(profiles, list):
            return jsonify({"error": "Invalid profiles format"}), 400
        
        if platform not in ['twitter', 'weibo']:
            return jsonify({"error": "Platform must be 'twitter' or 'weibo'"}), 400
        
        if not (1 <= time_range_days <= 30):
            return jsonify({"error": "Time range must be between 1 and 30 days"}), 400
        
        results = []
        total_posts = 0
        
        for profile_input in profiles:
            profile_input = profile_input.strip()
            if not profile_input:
                continue
            
            handle = parse_profile_handle(profile_input)
            result = {
                'profile': profile_input,
                'posts': [],
                'analysis': None,
                'posts_count': 0,
                'relevant_posts_count': 0,
                'error': None
            }
            
            try:
                if platform == 'twitter':
                    posts = get_twitter_posts(handle, days=time_range_days)
                else:
                    posts = get_weibo_posts(handle, days=time_range_days)
                
                result['posts_count'] = len(posts)
                relevant_posts = filter_posts_by_country(posts, country)
                result['relevant_posts_count'] = len(relevant_posts)
                total_posts += len(relevant_posts)
                
                if relevant_posts:
                    result['posts'] = relevant_posts
                    result['analysis'] = analyze_for_military_osint(handle, relevant_posts, country, platform)
                else:
                    result['error'] = f"No posts found related to {country} in last {time_range_days} day(s)"
            
            except Exception as e:
                result['error'] = str(e)
                logging.error(f"Error processing {profile_input}: {str(e)}")
            
            results.append(result)
        
        return jsonify({
            'country': country,
            'platform': platform,
            'time_range_days': time_range_days,
            'total_posts_analyzed': total_posts,
            'timestamp': datetime.now().isoformat(),
            'results': results
        })
    
    except Exception as e:
        logging.error(f"Error in osint_analyze: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
```

### Step 2: Create `requirements.txt`

```
Flask==3.0.0
Flask-CORS==4.0.0
snscrape==0.6.0.20240405
weibo-scraper==1.0.8
openai==1.3.0
python-dotenv==1.0.0
gunicorn==21.2.0
```

### Step 3: Create `Procfile`

```
web: gunicorn app:app
```

### Step 4: Create `.env` (Local Testing Only)

```
OPENAI_API_KEY=sk-your-actual-key-here
```

---

## 🌍 Deployment to Railway (Free Hosting)

### Step 1: Prepare GitHub Repository

```bash
# Initialize git repo
git init

# Create .gitignore
echo ".env" > .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# Add all files
git add .

# Create initial commit
git commit -m "Initial OSINT platform deployment"

# Push to GitHub (create repo first at github.com)
git remote add origin https://github.com/YOUR-USERNAME/military-osint-platform.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Railway

1. Go to **railway.app** → Sign up (free account)
2. Click **New Project** → **Deploy from GitHub**
3. Select your repository → **Authorize**
4. Railway auto-detects Flask
5. Go to **Variables** tab
6. Add environment variable:
   - Key: `OPENAI_API_KEY`
   - Value: `sk-your-openai-api-key`
7. Click **Deploy** → Wait 2-5 minutes
8. Go to **Settings** → Copy your **Railway URL** (e.g., `https://military-osint-prod.railway.app`)

### Step 3: Configure Frontend

1. Open `osint_platform.html` locally
2. Change backend URL from `http://localhost:5000` to your Railway URL
3. Save and open in browser

---

## 🧪 Local Testing (Before Deployment)

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variable
export OPENAI_API_KEY="sk-your-key"

# Run Flask server
python app.py
```

Open `osint_platform.html` in browser → Backend URL: `http://localhost:5000`

---

## 📊 Usage Workflow

1. **Set Target Country**: Select India, China, Pakistan, etc.
2. **Select Data Source**: Twitter/X or Weibo
3. **Choose Time Range**: Last 1, 3, or 7 days
4. **Add Source Accounts**: Enter verified military/defense accounts
5. **Click "INITIATE INTELLIGENCE GATHERING"**
6. **Review Intelligence Report**:
   - Executive Summary
   - Military Developments
   - Country Implications
   - Threat Assessment (LOW/MEDIUM/HIGH/CRITICAL)
   - Strategic Significance
   - Source Credibility
   - Original Source Posts

---

## 🔒 Security Notes

- Never commit `.env` to GitHub
- Use Railway's environment variables instead
- Only add trusted military/defense accounts as sources
- OpenAI API key is kept secret on server
- CORS enabled for local testing only

---

## 📈 Recommended Source Accounts (Examples)

**Indian Military Sources:**
- @GajrajCorps_IA
- @IndianArmy
- @IndianaNavy
- @IAF_MCC

**Chinese Military Sources:**
- @PLA (if available)
- @China_PLASSF

**International Defense:**
- @DefenseOnews
- @MilitaryTimes
- @DeptDefense

---

## 🚨 Troubleshooting

### Backend not connecting
- Verify Railway URL in frontend
- Check API key is set in Railway Variables
- Test `/health` endpoint: `RAILWAY_URL/health`

### No posts found
- Verify account exists (Twitter/Weibo)
- Check country spelling
- Try longer time range (7 days)

### OpenAI API errors
- Verify API key is valid
- Check API quota at openai.com
- Ensure account has gpt-4o-mini access

---

## 📝 License

This is an educational OSINT tool for authorized use only. Comply with applicable laws and terms of service.

