from flask import Flask, jsonify, request
from flask_cors import CORS
import snscrape.modules.twitter as sntwitter
from openai import OpenAI
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import logging
import json
import re

load_dotenv()

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)

# Initialize OpenAI client
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not set in environment variables")

client = OpenAI(api_key=OPENAI_API_KEY)

# Military OSINT relevant countries and regions
MILITARY_REGIONS = {
    'India': ['India', 'Indian', 'Indo-Pacific', 'South Asia', 'LAC', 'LoC', 'Kashmir', 'Himalayas', 'Navy', 'Army', 'Air Force'],
    'China': ['China', 'PLA', 'Xi Jinping', 'CCP', 'Beijing', 'Taiwan', 'South China Sea', 'PLASSF', 'PLAN', 'PLA Navy'],
    'Pakistan': ['Pakistan', 'Islamabad', 'Pakistani', 'PAF', 'Balochistan', 'Sindh', 'Punjab', 'Khyber'],
    'Russia': ['Russia', 'Putin', 'Moscow', 'Russian', 'Kremlin', 'Ukraine', 'Arctic', 'Siberia', 'FSB', 'GRU'],
    'US': ['USA', 'United States', 'Pentagon', 'Washington', 'American', 'NATO', 'Defense Department', 'CENTCOM', 'INDO-PACOM'],
    'UK': ['Britain', 'UK', 'United Kingdom', 'London', 'GCHQ', 'MI6', 'Royal Navy', 'RAF', 'SAS'],
    'Japan': ['Japan', 'Tokyo', 'Japanese', 'JSDF', 'Self-Defense Force', 'Emperor', 'Diet'],
    'South Korea': ['Korea', 'Seoul', 'South Korean', 'K-Army', 'DMZ', 'DPRK', 'North Korea'],
    'Israel': ['Israel', 'Tel Aviv', 'Israeli', 'IDF', 'Mossad', 'Gaza', 'West Bank', 'Palestine', 'Hamas'],
    'Iran': ['Iran', 'Tehran', 'Iranian', 'IRGC', 'Khomeini', 'Strait of Hormuz', 'Persian Gulf'],
    'EU': ['Europe', 'European', 'NATO', 'Brussels', 'Schengen', 'Union', 'President', 'Commission'],
}

def parse_profile_handle(profile_input):
    """Extract handle from URL or return as-is"""
    profile_input = profile_input.strip().lstrip('@')
    
    # Handle Weibo URLs
    if 'weibo.com' in profile_input:
        match = re.search(r'weibo\.com/([^/?]+)', profile_input)
        if match:
            return match.group(1)
    
    # Handle Twitter URLs
    if 'twitter.com' in profile_input or 'x.com' in profile_input:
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
        # Check if any keyword matches
        if any(keyword.lower() in text_lower for keyword in keywords):
            filtered.append(post)
    
    return filtered

def get_twitter_posts(handle, days=7):
    """Fetch tweets from Twitter using snscrape"""
    posts = []
    cutoff_date = datetime.now() - timedelta(days=days)
    
    try:
        logging.info(f"Fetching Twitter posts from @{handle}")
        count = 0
        for i, tweet in enumerate(sntwitter.TwitterUserScraper(handle).get_items()):
            # Stop if we've gone beyond time range
            if tweet.date and tweet.date.replace(tzinfo=None) < cutoff_date:
                logging.info(f"Reached cutoff date for @{handle}, stopping at {i} tweets")
                break
            
            # Only include posts within time range
            if tweet.date and tweet.date.replace(tzinfo=None) >= cutoff_date:
                posts.append({
                    'text': tweet.content,
                    'date': tweet.date.isoformat() if tweet.date else None,
                    'url': tweet.url if hasattr(tweet, 'url') else None
                })
                count += 1
            
            # Limit to 100 posts max per profile for performance
            if i >= 200:
                logging.info(f"Reached max fetch limit for @{handle}")
                break
        
        logging.info(f"Successfully fetched {len(posts)} posts from @{handle}")
        return posts
    except Exception as e:
        logging.error(f"Error fetching Twitter posts from @{handle}: {str(e)}")
        raise Exception(f"Error fetching Twitter posts: {str(e)}")

def get_weibo_posts(handle, days=7):
    """Fetch posts from Weibo using weibo-scraper"""
    posts = []
    cutoff_date = datetime.now() - timedelta(days=days)
    
    try:
        logging.info(f"Fetching Weibo posts from {handle}")
        from weibo_scraper import get_weibo_tweets_by_name
        
        count = 0
        for i, tweet in enumerate(get_weibo_tweets_by_name(name=handle, pages=2)):
            if hasattr(tweet, 'mblog') and hasattr(tweet.mblog, 'text'):
                text = tweet.mblog.text
                post_date = getattr(tweet.mblog, 'created_at', None)
                
                if post_date:
                    try:
                        if isinstance(post_date, str):
                            post_dt = datetime.strptime(post_date, '%a %b %d %H:%M:%S %z %Y')
                        else:
                            post_dt = post_date
                    except:
                        post_dt = datetime.now()
                    
                    if post_dt.replace(tzinfo=None) >= cutoff_date:
                        posts.append({
                            'text': text,
                            'date': post_dt.isoformat(),
                            'url': None
                        })
                        count += 1
            
            if i >= 30:
                logging.info(f"Reached max fetch limit for Weibo {handle}")
                break
        
        logging.info(f"Successfully fetched {len(posts)} posts from Weibo {handle}")
        return posts
    except Exception as e:
        logging.warning(f"Weibo scraping for {handle} failed: {str(e)}")
        # Return empty list if weibo-scraper fails (fallback graceful)
        return []

def analyze_for_military_osint(profile, posts, country, platform):
    """Military OSINT analysis with structured output"""
    if not posts:
        return None
    
    # Prepare posts text for analysis
    posts_text = "\n\n".join([
        f"Post {i+1} ({p['date']}): {p['text'][:300]}" 
        for i, p in enumerate(posts[:5])  # Limit to 5 most recent for token efficiency
    ])
    
    platform_name = "Twitter/X" if platform == "twitter" else "Weibo"
    
    analysis_prompt = f"""You are a military intelligence analyst specializing in OSINT (Open Source Intelligence) analysis.

Analyze these posts from @{profile} on {platform_name} specifically for intelligence related to {country}.

CRITICAL: Return response as VALID JSON ONLY (no markdown, no extra text).

Focus on:
1. Military/Defense developments and activities
2. Strategic implications for {country}
3. Geopolitical and security significance
4. Threat assessment to {country}
5. Source credibility and reliability

Return JSON with this EXACT structure:
{{
  "executive_summary": "1-2 sentence summary of key intelligence findings",
  "major_findings": {{
    "military_developments": [
      "Specific military development 1",
      "Specific military development 2",
      "Specific military development 3"
    ],
    "country_implications": [
      "How this affects {country} - implication 1",
      "How this affects {country} - implication 2",
      "How this affects {country} - implication 3"
    ],
    "threat_assessment": {{
      "level": "CRITICAL",
      "rationale": "Clear explanation of threat level - why CRITICAL/HIGH/MEDIUM/LOW"
    }},
    "strategic_significance": "Assessment of geopolitical and strategic importance to {country} and region",
    "source_credibility": "Assessment of source reliability, bias, and accuracy. Consider account history and verification status."
  }}
}}

Posts to analyze:
{posts_text}

RESPOND WITH ONLY VALID JSON. No markdown. No extra text."""

    try:
        logging.info(f"Analyzing {len(posts)} posts from @{profile} for {country}")
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": analysis_prompt
                }
            ],
            temperature=0.5,
            max_tokens=1200
        )
        
        analysis_text = response.choices[0].message.content.strip()
        logging.info(f"OpenAI response received for @{profile}")
        
        # Try to parse as JSON
        try:
            # Handle potential markdown code blocks
            if analysis_text.startswith("```json"):
                analysis_text = analysis_text[7:]
            if analysis_text.startswith("```"):
                analysis_text = analysis_text[3:]
            if analysis_text.endswith("```"):
                analysis_text = analysis_text[:-3]
            
            analysis_text = analysis_text.strip()
            analysis_json = json.loads(analysis_text)
            logging.info(f"Successfully parsed JSON analysis for @{profile}")
            return analysis_json
        except json.JSONDecodeError as e:
            logging.error(f"JSON parsing failed for @{profile}: {str(e)}")
            logging.error(f"Raw response: {analysis_text[:200]}")
            # Fallback response
            return {
                "executive_summary": "Analysis completed but formatting issue occurred. See source material.",
                "major_findings": {
                    "military_developments": [analysis_text[:200]],
                    "country_implications": [],
                    "threat_assessment": {
                        "level": "UNASSESSED",
                        "rationale": "Could not parse structured response. Review source material directly."
                    },
                    "strategic_significance": "Review analysis failed to format properly.",
                    "source_credibility": "Source evaluation in progress"
                }
            }
    except Exception as e:
        logging.error(f"OpenAI API error for @{profile}: {str(e)}")
        raise Exception(f"Error with OpenAI analysis: {str(e)}")

@app.route('/api/osint/analyze', methods=['POST'])
def osint_analyze():
    """Military OSINT analysis endpoint"""
    try:
        data = request.get_json()
        platform = data.get('platform', 'twitter').lower()
        country = data.get('country', '').strip()
        profiles = data.get('profiles', [])
        time_range_days = data.get('time_range_days', 7)
        
        logging.info(f"OSINT request: country={country}, platform={platform}, profiles={len(profiles)}, days={time_range_days}")
        
        # Validate inputs
        if not country:
            return jsonify({"error": "Country is required for OSINT analysis"}), 400
        
        if not profiles or not isinstance(profiles, list):
            return jsonify({"error": "Invalid profiles format. Expected list of profiles."}), 400
        
        # Filter out empty profiles
        profiles = [p.strip() for p in profiles if p.strip()]
        
        if not profiles:
            return jsonify({"error": "At least one profile is required"}), 400
        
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
                logging.info(f"Processing profile: {profile_input} (handle: {handle})")
                
                # Fetch posts based on platform
                if platform == 'twitter':
                    posts = get_twitter_posts(handle, days=time_range_days)
                else:  # weibo
                    posts = get_weibo_posts(handle, days=time_range_days)
                
                result['posts_count'] = len(posts)
                logging.info(f"Fetched {len(posts)} total posts from {profile_input}")
                
                # Filter by country relevance
                relevant_posts = filter_posts_by_country(posts, country)
                result['relevant_posts_count'] = len(relevant_posts)
                total_posts += len(relevant_posts)
                
                logging.info(f"Found {len(relevant_posts)} posts relevant to {country} from {profile_input}")
                
                if relevant_posts:
                    result['posts'] = relevant_posts
                    # Analyze with OpenAI
                    analysis = analyze_for_military_osint(handle, relevant_posts, country, platform)
                    result['analysis'] = analysis
                    logging.info(f"Analysis completed for {profile_input}")
                else:
                    result['error'] = f"No posts found related to {country} in last {time_range_days} day(s)"
                    logging.warning(f"No relevant posts found for {profile_input}")
            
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
        logging.error(f"Fatal error in osint_analyze: {str(e)}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@app.route('/api/countries', methods=['GET'])
def get_countries():
    """Get list of available countries for OSINT analysis"""
    return jsonify({"countries": list(MILITARY_REGIONS.keys())})

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()}), 200

@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        "name": "Military OSINT Intelligence Platform",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "health": "/health",
            "analyze": "POST /api/osint/analyze",
            "countries": "GET /api/countries"
        }
    }), 200

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('DEBUG', 'False').lower() == 'true'
    logging.info(f"Starting Military OSINT Platform on port {port}")
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
