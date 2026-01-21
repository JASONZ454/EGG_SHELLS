# Save this as daybringer_ultimate.py
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import requests
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json
import time
import re
import html

print("=" * 60)
print("🌅 DAYBRINGER ULTIMATE - NEWS EDITION")
print("=" * 60)

# Load environment variables
load_dotenv('gale.env')

# 🔹 4. Add HTTPS setup code to your Python file
SSL_CERT_PATH = os.getenv("SSL_CERT_PATH")
SSL_KEY_PATH = os.getenv("SSL_KEY_PATH")

ssl_context = None

if SSL_CERT_PATH and SSL_KEY_PATH:
    if os.path.exists(SSL_CERT_PATH) and os.path.exists(SSL_KEY_PATH):
        ssl_context = (SSL_CERT_PATH, SSL_KEY_PATH)
        print("🔐 HTTPS ENABLED (SSL certificates loaded)")
    else:
        print("⚠️ SSL paths set but files not found — falling back to HTTP")
else:
    print("ℹ️ HTTPS not configured — running HTTP")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates")
)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'daybringer-ultimate-2024')
socketio = SocketIO(app, cors_allowed_origins="*")

# Check API keys immediately
news_api_key = os.getenv("NEWS_API_KEY", "7e1b8a7b29984aae8137f5cf63b3a96e")
business_api_key = os.getenv("BUSINESS_API_KEY", "")
business_api_key_backup = os.getenv("BUSINESS_API_KEY_BACKUP", "")
weather_api_key = os.getenv("WEATHER_API_KEY", "")
oopspam_api_key = os.getenv("OOPSPAM_API_KEY", "")
tech_news_api_key = os.getenv("TECH_NEWS_API_KEY", "")

print(f"News API Key: {'✓ LOADED' if news_api_key else '✗ MISSING'}")
print(f"Business API Key: {'✓ LOADED' if business_api_key else '✗ MISSING'}")
print(f"Business Backup API Key: {'✓ LOADED' if business_api_key_backup else '✗ MISSING'}")
print(f"Weather API Key: {'✓ LOADED' if weather_api_key else '✗ MISSING'}")
print(f"OOPSpam API Key: {'✓ LOADED' if oopspam_api_key else '✗ MISSING'}")
print(f"Tech News API Key: {'✓ LOADED' if tech_news_api_key else '✗ MISSING'}")

class NewsFetcher:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2"
        self.last_fetch = None
        self.cache = {"data": None, "timestamp": None}
        self.cache_duration = 300  # 5 minutes
        
    def fetch_news(self, category="top-headlines", country="us", query=None, page_size=10):
        """Fetch news from NewsAPI"""
        print(f"[NEWS] Fetching: {category}, country={country}, query={query}")
        
        # Check cache first
        if (self.cache["timestamp"] and 
            (datetime.now() - self.cache["timestamp"]).seconds < self.cache_duration and
            self.cache["data"]):
            print("[NEWS] Using cached data")
            return {"status": "success", "data": self.cache["data"], "cached": True}
        
        params = {
            "apiKey": self.api_key,
            "country": country,
            "pageSize": page_size
        }
        
        if query:
            params["q"] = query
            url = f"{self.base_url}/everything"
        else:
            url = f"{self.base_url}/top-headlines"
            
        try:
            print(f"[NEWS] Request URL: {url}")
            print(f"[NEWS] Request params: {params}")
            
            response = requests.get(url, params=params, timeout=10)
            status_code = response.status_code
            
            print(f"[NEWS] Response status: {status_code}")
            
            if status_code == 200:
                data = response.json()
                
                # Cache the results
                self.cache = {
                    "data": data,
                    "timestamp": datetime.now()
                }
                self.last_fetch = datetime.now()
                
                print(f"[NEWS] Success! Got {data.get('totalResults', 0)} articles")
                return {
                    "status": "success",
                    "connection": "YES",
                    "data": data,
                    "cached": False,
                    "articles_count": data.get('totalResults', 0)
                }
            else:
                print(f"[NEWS] API Error: {response.text}")
                return {
                    "status": "error",
                    "connection": "YES" if status_code != 408 else "NO",
                    "error": f"API Error {status_code}: {response.text}",
                    "cached": False
                }
                
        except requests.exceptions.ConnectionError:
            print("[NEWS] Connection Error")
            return {
                "status": "error",
                "connection": "NO",
                "error": "Network connection failed",
                "cached": False
            }
        except requests.exceptions.Timeout:
            print("[NEWS] Timeout Error")
            return {
                "status": "error",
                "connection": "YES",
                "error": "Request timeout",
                "cached": False
            }
        except Exception as e:
            print(f"[NEWS] Unexpected Error: {str(e)}")
            return {
                "status": "error",
                "connection": "YES",
                "error": f"Unexpected error: {str(e)}",
                "cached": False
            }
    
    def format_news_html(self, articles, max_articles=5):
        """Format news articles as HTML"""
        if not articles or len(articles) == 0:
            return '<div class="news-item error"><p>No news articles available.</p></div>'
        
        html_output = '<div class="news-container">'
        
        for i, article in enumerate(articles[:max_articles]):
            title = article.get('title', 'No Title').replace("'", "&#39;").replace('"', "&#34;")
            description = article.get('description', 'No description available')
            url = article.get('url', '#')
            source = article.get('source', {}).get('name', 'Unknown')
            published_at = article.get('publishedAt', '')
            
            # Format date
            if published_at:
                try:
                    pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                    published_at = pub_date.strftime("%b %d, %Y %I:%M %p")
                except:
                    published_at = published_at[:10]
            
            html_output += f'''
            <div class="news-item" data-index="{i}">
                <div class="news-header">
                    <span class="news-source">{source}</span>
                    <span class="news-date">{published_at}</span>
                </div>
                <h3 class="news-title">{title}</h3>
                <p class="news-description">{description}</p>
                <div class="news-footer">
                    <a href="{url}" target="_blank" class="news-link">Read full article →</a>
                </div>
            </div>
            '''
        
        html_output += '</div>'
        return html_output

class SpamProtector:
    """Protect against spam and abuse using OOPSpam API"""
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.oopspam.com/spam"
        self.request_cache = {}  # Track requests per IP
        self.cooldown_seconds = 5
        self.enabled = True  # Can be toggled by admin
        self.whitelist = set()  # IPs to bypass spam checks
    
    def check_spam(self, message, ip_address="0.0.0.0"):
        """Check if message is spam using OOPSpam API"""
        # If spam protection is disabled, allow everything
        if not self.enabled:
            print(f"[SPAM] Spam protection disabled, allowing message from {ip_address}")
            return {"is_spam": False, "confidence": 0}
        
        # If IP is whitelisted, bypass spam check
        if ip_address in self.whitelist:
            print(f"[SPAM] IP {ip_address} is whitelisted, bypassing spam check")
            return {"is_spam": False, "confidence": 0}
        
        if not self.api_key:
            print("[SPAM] No API key, skipping spam check")
            return {"is_spam": False, "confidence": 0}
        
        # Check rate limiting first
        if not self._check_rate_limit(ip_address):
            print(f"[SPAM] Rate limit exceeded for {ip_address}")
            return {"is_spam": True, "reason": "RATE_LIMIT", "confidence": 100}
        
        try:
            print(f"[SPAM] Checking message from {ip_address}: {message[:50]}...")
            
            payload = {
                "text": message,
                "checkPhishing": True,
                "checkProfanity": True
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                is_spam = result.get("spam", False)
                score = result.get("score", 0)
                
                print(f"[SPAM] Score: {score}, Is Spam: {is_spam}")
                
                return {
                    "is_spam": is_spam,
                    "confidence": score,
                    "reason": result.get("reason", "")
                }
            else:
                print(f"[SPAM] API Error: {response.status_code}")
                # If API fails, allow message through
                return {"is_spam": False, "confidence": 0}
        
        except Exception as e:
            print(f"[SPAM] Error: {str(e)}")
            # If API fails, allow message through
            return {"is_spam": False, "confidence": 0}
    
    def _check_rate_limit(self, ip_address):
        """Check if IP is rate limited"""
        current_time = time.time()
        
        if ip_address in self.request_cache:
            last_request_time = self.request_cache[ip_address]
            time_diff = current_time - last_request_time
            
            if time_diff < self.cooldown_seconds:
                print(f"[SPAM] {ip_address} on cooldown ({time_diff:.1f}s/{self.cooldown_seconds}s)")
                return False
        
        # Update last request time
        self.request_cache[ip_address] = current_time
        
        # Clean old entries
        self._cleanup_cache(current_time)
        
        return True
    
    def _cleanup_cache(self, current_time, max_age=3600):
        """Remove old entries from cache"""
        expired = [ip for ip, t in self.request_cache.items() if current_time - t > max_age]
        for ip in expired:
            del self.request_cache[ip]
    
    def get_cooldown_remaining(self, ip_address):
        """Get remaining cooldown time for IP"""
        if ip_address not in self.request_cache:
            return 0
        
        current_time = time.time()
        last_request_time = self.request_cache[ip_address]
        time_diff = current_time - last_request_time
        remaining = max(0, self.cooldown_seconds - time_diff)
        
        return round(remaining, 1)

class TechFetcher:
    """Fetch technology news from GNews API"""
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://gnews.io/api/v4/search"
        self.cache = {"data": None, "timestamp": None}
        self.cache_duration = 600  # 10 minutes
    
    def fetch_tech_news(self):
        """Fetch tech news from GNews"""
        print(f"[TECH] Fetching tech news")
        
        # Check cache first
        if (self.cache["timestamp"] and 
            (datetime.now() - self.cache["timestamp"]).seconds < self.cache_duration and
            self.cache["data"]):
            print("[TECH] Using cached data")
            return {"status": "success", "data": self.cache["data"], "cached": True}
        
        params = {
            "q": "technology",
            "lang": "en",
            "sortby": "publishedAt",
            "token": self.api_key
        }
        
        try:
            print(f"[TECH] Fetching from: {self.base_url}")
            response = requests.get(self.base_url, params=params, timeout=10)
            status_code = response.status_code
            
            print(f"[TECH] Response status: {status_code}")
            
            if status_code == 200:
                data = response.json()
                
                # Cache the results
                self.cache = {
                    "data": data,
                    "timestamp": datetime.now()
                }
                
                print(f"[TECH] Success! Got tech news data")
                articles = data.get('articles', [])
                return {
                    "status": "success",
                    "connection": "YES",
                    "data": data,
                    "cached": False,
                    "articles_count": len(articles)
                }
            else:
                print(f"[TECH] API Error: {response.text}")
                return {
                    "status": "error",
                    "connection": "YES" if status_code != 408 else "NO",
                    "error": f"API Error {status_code}",
                    "cached": False
                }
                
        except requests.exceptions.ConnectionError:
            print("[TECH] Connection Error")
            return {
                "status": "error",
                "connection": "NO",
                "error": "Network connection failed",
                "cached": False
            }
        except requests.exceptions.Timeout:
            print("[TECH] Timeout Error")
            return {
                "status": "error",
                "connection": "YES",
                "error": "Request timeout",
                "cached": False
            }
        except Exception as e:
            print(f"[TECH] Unexpected Error: {str(e)}")
            return {
                "status": "error",
                "connection": "YES",
                "error": f"Unexpected error: {str(e)}",
                "cached": False
            }
    
    def format_tech_news_html(self, data):
        """Format tech news articles as HTML"""
        articles = data.get('articles', [])
        
        if not articles or len(articles) == 0:
            return '<div class="news-item error"><p>No tech news available.</p></div>'
        
        html_output = '<div class="news-container">'
        
        for i, article in enumerate(articles[:5]):
            title = article.get('title', 'No Title').replace("'", "&#39;").replace('"', "&#34;")
            description = article.get('description', 'No description')
            url = article.get('url', '#')
            source = article.get('source', {}).get('name', 'Unknown')
            published_at = article.get('publishedAt', '')
            
            # Format date
            if published_at:
                try:
                    pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                    published_at = pub_date.strftime("%b %d, %Y %I:%M %p")
                except:
                    published_at = published_at[:10]
            
            html_output += f'''
            <div class="news-item" data-index="{i}">
                <div class="news-header">
                    <span class="news-source">{source}</span>
                    <span class="news-date">{published_at}</span>
                </div>
                <h3 class="news-title">{title}</h3>
                <p class="news-description">{description}</p>
                <div class="news-footer">
                    <a href="{url}" target="_blank" class="news-link">Read full article →</a>
                </div>
            </div>
            '''
        
        html_output += '</div>'
        return html_output

class BusinessFetcher:
    """Fetch business news from multiple sources with fallback"""
    def __init__(self, api_key, backup_api_key=None):
        self.api_key = api_key
        self.backup_api_key = backup_api_key
        self.base_url = "https://api.marketaux.com/v1/news/all"
        self.backup_url = "https://www.alphavantage.co/query"
        self.cache = {"data": None, "timestamp": None}
        self.cache_duration = 3600  # 1 hour
    
    def fetch_business_news(self):
        """Fetch business news from MarketAux with AlphaVantage fallback"""
        print(f"[BUSINESS] Fetching business news")
        
        # Check cache first
        if (self.cache["timestamp"] and 
            (datetime.now() - self.cache["timestamp"]).seconds < self.cache_duration and
            self.cache["data"]):
            print("[BUSINESS] Using cached data")
            return {"status": "success", "data": self.cache["data"], "cached": True}
        
        params = {
            "api_token": self.api_key,
            "search": "business",
            "limit": 10
        }
        
        try:
            print(f"[BUSINESS] Fetching from: {self.base_url}")
            response = requests.get(self.base_url, params=params, timeout=10)
            status_code = response.status_code
            
            print(f"[BUSINESS] Response status: {status_code}")
            
            if status_code == 200:
                data = response.json()
                articles = data.get('data', []) if isinstance(data, dict) else data
                
                # Check if articles are recent (2026)
                if articles:
                    recent_articles = self._filter_recent_articles(articles)
                    if recent_articles and len(recent_articles) > 0:
                        print(f"[BUSINESS] Got {len(articles)} articles, {len(recent_articles)} are recent")
                        # Cache and return
                        self.cache = {
                            "data": data,
                            "timestamp": datetime.now()
                        }
                        return {
                            "status": "success",
                            "connection": "YES",
                            "data": data,
                            "cached": False,
                            "articles_count": len(articles),
                            "source": "marketaux"
                        }
                
                # Articles are old, try backup API
                print(f"[BUSINESS] Articles are old, trying backup API")
                return self._fetch_alphavantage_news()
            else:
                print(f"[BUSINESS] MarketAux failed, trying backup API")
                return self._fetch_alphavantage_news()
                
        except Exception as e:
            print(f"[BUSINESS] MarketAux Error: {str(e)}, trying backup API")
            return self._fetch_alphavantage_news()
    
    def _filter_recent_articles(self, articles):
        """Filter articles from current year (2026)"""
        recent = []
        current_year = datetime.now().year
        
        for article in articles:
            pub_date = article.get('published_at', '')
            if pub_date:
                try:
                    date_obj = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                    if date_obj.year == current_year:
                        recent.append(article)
                except:
                    # If can't parse, include it
                    recent.append(article)
        
        return recent
    
    def _fetch_alphavantage_news(self):
        """Fallback to AlphaVantage API"""
        if not self.backup_api_key:
            print("[BUSINESS] No backup API key available")
            return {
                "status": "error",
                "connection": "NO",
                "error": "Both APIs failed and no backup available",
                "cached": False
            }
        
        params = {
            "function": "NEWS_SENTIMENT",
            "topics": "finance",
            "apikey": self.backup_api_key
        }
        
        try:
            print(f"[BUSINESS] Fetching from AlphaVantage: {self.backup_url}")
            response = requests.get(self.backup_url, params=params, timeout=10)
            status_code = response.status_code
            
            print(f"[BUSINESS] AlphaVantage Response status: {status_code}")
            
            if status_code == 200:
                data = response.json()
                
                # AlphaVantage returns items in "feed" key
                if "feed" in data:
                    # Cache and return
                    self.cache = {
                        "data": data,
                        "timestamp": datetime.now()
                    }
                    
                    return {
                        "status": "success",
                        "connection": "YES",
                        "data": data,
                        "cached": False,
                        "articles_count": len(data.get("feed", [])),
                        "source": "alphavantage"
                    }
                else:
                    print(f"[BUSINESS] AlphaVantage error: {data}")
                    return {
                        "status": "error",
                        "connection": "YES",
                        "error": f"AlphaVantage API Error",
                        "cached": False
                    }
            else:
                print(f"[BUSINESS] AlphaVantage Error: {response.text}")
                return {
                    "status": "error",
                    "connection": "YES" if status_code != 408 else "NO",
                    "error": f"API Error {status_code}",
                    "cached": False
                }
                
        except Exception as e:
            print(f"[BUSINESS] AlphaVantage Exception: {str(e)}")
            return {
                "status": "error",
                "connection": "NO",
                "error": f"Backup API error: {str(e)}",
                "cached": False
            }
    
    def format_business_news_html(self, data, source="marketaux"):
        """Format business news articles as HTML"""
        # Handle both MarketAux and AlphaVantage formats
        if source == "alphavantage":
            articles = data.get('feed', [])
        else:
            articles = data.get('data', []) if isinstance(data, dict) else data
        
        if not articles or len(articles) == 0:
            return '<div class="news-item error"><p>No business news available.</p></div>'
        
        html_output = '<div class="news-container">'
        
        for i, article in enumerate(articles[:5]):
            if source == "alphavantage":
                # AlphaVantage format
                title = article.get('title', 'No Title').replace("'", "&#39;").replace('"', "&#34;")
                description = article.get('summary', 'No summary available')
                url = article.get('url', '#')
                source_name = article.get('source', 'Unknown')
                published_at = article.get('time_published', '')
                
                # Format date (AlphaVantage: YYYYMMDDTHHMMSS)
                if published_at:
                    try:
                        pub_date = datetime.strptime(published_at[:8], "%Y%m%d")
                        published_at = pub_date.strftime("%b %d, %Y")
                    except:
                        published_at = published_at[:10]
            else:
                # MarketAux format
                title = article.get('title', 'No Title').replace("'", "&#39;").replace('"', "&#34;")
                description = article.get('description', 'No description')
                url = article.get('url', '#')
                source_name = article.get('source', 'Unknown')
                published_at = article.get('published_at', '')
                
                # Format date
                if published_at:
                    try:
                        pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                        published_at = pub_date.strftime("%b %d, %Y %I:%M %p")
                    except:
                        published_at = published_at[:10]
            
            html_output += f'''
            <div class="news-item" data-index="{i}">
                <div class="news-header">
                    <span class="news-source">{source_name}</span>
                    <span class="news-date">{published_at}</span>
                </div>
                <h3 class="news-title">{title}</h3>
                <p class="news-description">{description}</p>
                <div class="news-footer">
                    <a href="{url}" target="_blank" class="news-link">Read full article →</a>
                </div>
            </div>
            '''
        
        html_output += '</div>'
        return html_output

class WeatherFetcher:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5/weather"
        self.cache = {"data": None, "timestamp": None}
        self.cache_duration = 600  # 10 minutes
    
    def fetch_weather(self, city="London"):
        """Fetch weather from OpenWeatherMap"""
        print(f"[WEATHER] Fetching weather for: {city}")
        
        # Check cache first
        if (self.cache["timestamp"] and 
            (datetime.now() - self.cache["timestamp"]).seconds < self.cache_duration and
            self.cache["data"]):
            print("[WEATHER] Using cached data")
            return {"status": "success", "data": self.cache["data"], "cached": True}
        
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric"
        }
        
        try:
            print(f"[WEATHER] Fetching from: {self.base_url}")
            response = requests.get(self.base_url, params=params, timeout=10)
            status_code = response.status_code
            
            print(f"[WEATHER] Response status: {status_code}")
            
            if status_code == 200:
                data = response.json()
                
                # Cache the results
                self.cache = {
                    "data": data,
                    "timestamp": datetime.now()
                }
                
                print(f"[WEATHER] Success! Got weather data for {city}")
                return {
                    "status": "success",
                    "connection": "YES",
                    "data": data,
                    "cached": False
                }
            else:
                print(f"[WEATHER] API Error: {response.text}")
                return {
                    "status": "error",
                    "connection": "YES" if status_code != 408 else "NO",
                    "error": f"City not found or API error {status_code}",
                    "cached": False
                }
                
        except requests.exceptions.ConnectionError:
            print("[WEATHER] Connection Error")
            return {
                "status": "error",
                "connection": "NO",
                "error": "Network connection failed",
                "cached": False
            }
        except requests.exceptions.Timeout:
            print("[WEATHER] Timeout Error")
            return {
                "status": "error",
                "connection": "YES",
                "error": "Request timeout",
                "cached": False
            }
        except Exception as e:
            print(f"[WEATHER] Unexpected Error: {str(e)}")
            return {
                "status": "error",
                "connection": "YES",
                "error": f"Unexpected error: {str(e)}",
                "cached": False
            }
    
    def format_weather_html(self, data):
        """Format weather data as HTML"""
        try:
            city_name = data.get('name', 'Unknown City')
            country = data.get('sys', {}).get('country', '')
            temp = data.get('main', {}).get('temp', 'N/A')
            feels_like = data.get('main', {}).get('feels_like', 'N/A')
            humidity = data.get('main', {}).get('humidity', 'N/A')
            pressure = data.get('main', {}).get('pressure', 'N/A')
            description = data.get('weather', [{}])[0].get('description', 'No description')
            wind_speed = data.get('wind', {}).get('speed', 'N/A')
            
            html_output = f'''
            <div class="weather-container">
                <div class="weather-header">
                    <h3 style="margin: 0; color: #667eea;">🌍 Weather in {city_name}, {country}</h3>
                </div>
                <div style="background: rgba(102, 126, 234, 0.1); border-radius: 10px; padding: 20px; margin: 15px 0;">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 15px;">
                        <div>
                            <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">Temperature</div>
                            <div style="font-size: 2em; font-weight: bold; color: #667eea;">{temp}°C</div>
                        </div>
                        <div>
                            <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">Feels Like</div>
                            <div style="font-size: 2em; font-weight: bold; color: #764ba2;">{feels_like}°C</div>
                        </div>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                        <div>
                            <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">Humidity</div>
                            <div style="font-size: 1.5em; color: #4CAF50;">{humidity}%</div>
                        </div>
                        <div>
                            <div style="font-size: 0.9em; color: #aaa; margin-bottom: 5px;">Wind Speed</div>
                            <div style="font-size: 1.5em; color: #FF9800;">{wind_speed} m/s</div>
                        </div>
                    </div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 15px; text-align: center;">
                    <div style="font-size: 1.2em; color: #ccc; text-transform: capitalize; margin-bottom: 10px;">{description}</div>
                    <div style="font-size: 0.9em; color: #999;">Pressure: {pressure} hPa</div>
                </div>
            </div>
            '''
            return html_output
        except Exception as e:
            return f'<div class="error">Error formatting weather data: {str(e)}</div>'

class AdminManager:
    """Manage admin settings and spam configuration"""
    def __init__(self):
        self.spam_protection_enabled = True
        self.whitelist = set()
    
    def toggle_spam_protection(self, enabled):
        self.spam_protection_enabled = enabled
        print(f"[ADMIN] Spam protection {'ENABLED' if enabled else 'DISABLED'}")
        return self.spam_protection_enabled
    
    def add_to_whitelist(self, ip_address):
        self.whitelist.add(ip_address)
        print(f"[ADMIN] Added {ip_address} to whitelist")
    
    def remove_from_whitelist(self, ip_address):
        self.whitelist.discard(ip_address)
        print(f"[ADMIN] Removed {ip_address} from whitelist")
    
    def clear_whitelist(self):
        self.whitelist.clear()
        print(f"[ADMIN] Whitelist cleared")
    
    def get_status(self):
        return {
            "spam_protection_enabled": self.spam_protection_enabled,
            "whitelist": list(self.whitelist)
        }

news_fetcher = NewsFetcher(news_api_key)
admin_manager = AdminManager()
business_fetcher = BusinessFetcher(business_api_key, business_api_key_backup) if business_api_key else None
weather_fetcher = WeatherFetcher(weather_api_key) if weather_api_key else None
tech_fetcher = TechFetcher(tech_news_api_key) if tech_news_api_key else None
spam_protector = SpamProtector(oopspam_api_key) if oopspam_api_key else None

# Sync spam protector with admin settings
if spam_protector:
    spam_protector.enabled = admin_manager.spam_protection_enabled
    spam_protector.whitelist = admin_manager.whitelist

print(f"\n[INIT] Fetchers initialized:")
print(f"  news_fetcher: {'✓' if news_fetcher else '✗'}")
print(f"  business_fetcher: {'✓' if business_fetcher else '✗'}")
print(f"  weather_fetcher: {'✓' if weather_fetcher else '✗'}")
print(f"  tech_fetcher: {'✓' if tech_fetcher else '✗'}")
print(f"  spam_protector: {'✓' if spam_protector else '✗'}")
print(f"  weather_api_key length: {len(weather_api_key) if weather_api_key else 0}\n")

@app.route('/')
def index():
    """Main page with news dashboard"""
    news_result = news_fetcher.fetch_news()
    
    if news_result["status"] == "success":
        articles = news_result["data"].get("articles", [])[:6]
        news_html = news_fetcher.format_news_html(articles)
        connection_status = "✓ CONNECTED" if news_result.get("connection") == "YES" else "✗ DISCONNECTED"
    else:
        articles = []
        news_html = f'<div class="error">Failed to load news: {news_result.get("error", "Unknown error")}</div>'
        connection_status = "✗ DISCONNECTED"
    
    return render_template('index.html', 
                         news_html=news_html,
                         articles_count=len(articles),
                         connection_status=connection_status)

@app.route('/chat', methods=['POST'])
def chat():
    """Chat endpoint - now only handles news queries"""
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        user_ip = request.remote_addr
        
        if not user_message:
            return jsonify({
                'success': False,
                'html': '<div class="error">Please enter a message</div>'
            })
        
        # Check spam protection
        if spam_protector:
            spam_result = spam_protector.check_spam(user_message, user_ip)
            
            if spam_result["is_spam"]:
                cooldown_remaining = spam_protector.get_cooldown_remaining(user_ip)
                reason = spam_result.get("reason", "SPAM_DETECTED")
                
                if reason == "RATE_LIMIT":
                    error_html = f'''
                    <div class="error-response">
                        <div class="error-icon">⏱️</div>
                        <h3>Cooldown Active</h3>
                        <p>Please wait {cooldown_remaining} seconds before making another request.</p>
                        <small>This protects our API from overuse.</small>
                    </div>
                    '''
                else:
                    error_html = f'''
                    <div class="error-response">
                        <div class="error-icon">🚨</div>
                        <h3>Message Flagged</h3>
                        <p>Your message was identified as spam or abuse (Confidence: {spam_result.get("confidence", 0)}).</p>
                        <small>Please try a different message.</small>
                    </div>
                    '''
                
                print(f"[CHAT] Message blocked from {user_ip}: {reason}")
                return jsonify({
                    'success': True,
                    'html': error_html,
                    'type': 'blocked',
                    'cooldown_remaining': cooldown_remaining
                })
        
        query_lower = user_message.lower()
        
        # Check for weather first
        if "weather" in query_lower or "temperature" in query_lower or "forecast" in query_lower:
            print(f"[WEATHER] Weather query detected: {user_message}")
            print(f"[WEATHER] weather_fetcher is: {weather_fetcher}")
            
            if not weather_fetcher:
                print(f"[WEATHER] ERROR: weather_fetcher is None!")
                return jsonify({
                    'success': False,
                    'html': '<div class="error">Weather API not configured - check server logs</div>'
                })
            
            # Extract city name if provided, otherwise default to Toronto
            city = "Toronto"
            if "weather in" in query_lower:
                parts = query_lower.split("weather in")
                if len(parts) > 1:
                    city = parts[1].strip()
            elif "weather for" in query_lower:
                parts = query_lower.split("weather for")
                if len(parts) > 1:
                    city = parts[1].strip()
            
            weather_result = weather_fetcher.fetch_weather(city)
            
            if weather_result["status"] == "success":
                weather_html = weather_fetcher.format_weather_html(weather_result["data"])
                
                response_html = f'''
                <div class="news-response">
                    {weather_html}
                    <div class="news-stats">
                        <small>Weather data for {city} | Connection: {weather_result.get('connection', 'N/A')} | Status: ✓</small>
                    </div>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': response_html,
                    'type': 'weather',
                    'news_data': {
                        "connection": weather_result.get("connection", "YES"),
                        "status": "success"
                    }
                })
            else:
                error_html = f'''
                <div class="error-response">
                    <div class="error-icon">⚠️</div>
                    <h3>Weather Fetch Failed</h3>
                    <p>Error: {weather_result.get('error', 'Unknown error')}</p>
                    <p>Connection: {weather_result.get('connection', 'NO')}</p>
                    <small>Please check your weather API configuration or try a different city.</small>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': error_html,
                    'type': 'error'
                })
        
        # Check for business news
        if "business" in query_lower or "finance" in query_lower or "market" in query_lower:
            print(f"[BUSINESS] Business news query detected: {user_message}")
            
            if not business_fetcher:
                return jsonify({
                    'success': False,
                    'html': '<div class="error">Business API not configured</div>'
                })
            
            business_result = business_fetcher.fetch_business_news()
            
            if business_result["status"] == "success":
                # Handle both list and dict responses
                articles = business_result["data"].get("data", []) if isinstance(business_result["data"], dict) else business_result["data"]
                source = business_result.get("source", "marketaux")
                business_html = business_fetcher.format_business_news_html(business_result["data"], source=source)
                
                response_html = f'''
                <div class="news-response">
                    <div class="ai-intro">
                        <strong>📈 Latest Business News {f"({source.upper()})" if source == "alphavantage" else ""}</strong>
                    </div>
                    {business_html}
                    <div class="news-stats">
                        <small>Fetched {len(articles)} articles | Connection: {business_result.get('connection', 'N/A')} | Status: ✓ | Source: {source.upper()}</small>
                    </div>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': response_html,
                    'type': 'business',
                    'news_data': {
                        "articles_count": len(articles),
                        "connection": business_result.get("connection", "YES"),
                        "status": "success"
                    }
                })
            else:
                error_html = f'''
                <div class="error-response">
                    <div class="error-icon">⚠️</div>
                    <h3>Business News Fetch Failed</h3>
                    <p>Error: {business_result.get('error', 'Unknown error')}</p>
                    <p>Connection: {business_result.get('connection', 'NO')}</p>
                    <small>Please check your business API configuration.</small>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': error_html,
                    'type': 'error'
                })
        
        # Check for tech news
        if "tech" in query_lower or "technology" in query_lower or "software" in query_lower or "code" in query_lower:
            print(f"[TECH] Tech news query detected: {user_message}")
            
            if not tech_fetcher:
                return jsonify({
                    'success': False,
                    'html': '<div class="error">Tech News API not configured</div>'
                })
            
            tech_result = tech_fetcher.fetch_tech_news()
            
            if tech_result["status"] == "success":
                articles = tech_result["data"].get("articles", [])
                tech_html = tech_fetcher.format_tech_news_html(tech_result["data"])
                
                response_html = f'''
                <div class="news-response">
                    <div class="ai-intro">
                        <strong>💻 Latest Technology News</strong>
                    </div>
                    {tech_html}
                    <div class="news-stats">
                        <small>Fetched {len(articles)} articles | Connection: {tech_result.get('connection', 'N/A')} | Status: ✓</small>
                    </div>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': response_html,
                    'type': 'tech',
                    'news_data': {
                        "articles_count": len(articles),
                        "connection": tech_result.get("connection", "YES"),
                        "status": "success"
                    }
                })
            else:
                error_html = f'''
                <div class="error-response">
                    <div class="error-icon">⚠️</div>
                    <h3>Tech News Fetch Failed</h3>
                    <p>Error: {tech_result.get('error', 'Unknown error')}</p>
                    <p>Connection: {tech_result.get('connection', 'NO')}</p>
                    <small>Please check your tech news API configuration.</small>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': error_html,
                    'type': 'error'
                })
        
        # Simple check: if "news" is anywhere in the message, show news
        if "news" in query_lower or "headlines" in query_lower:
            print(f"[NEWS] News query detected: {user_message}")
            
            # Optional: detect category if present (you can expand this later)
            category = None
            if "tech" in query_lower or "technology" in query_lower:
                category = "technology"
            elif "business" in query_lower or "finance" in query_lower:
                category = "business"
            elif "sports" in query_lower:
                category = "sports"
            # ... add more categories if you want
            
            news_result = news_fetcher.fetch_news(
                query=category if category else None
            )
            
            if news_result["status"] == "success":
                articles = news_result["data"].get("articles", [])
                news_html = news_fetcher.format_news_html(articles)
                
                response_html = f'''
                <div class="news-response">
                    <div class="ai-intro">
                        <strong>📰 Latest News Update</strong>
                    </div>
                    {news_html}
                    <div class="news-stats">
                        <small>Fetched {len(articles)} articles | Connection: {news_result.get('connection', 'N/A')} | Status: ✓</small>
                    </div>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': response_html,
                    'type': 'news',
                    'news_data': {
                        "articles_count": len(articles),
                        "connection": news_result.get("connection", "YES"),
                        "status": "success"
                    }
                })
            else:
                error_html = f'''
                <div class="error-response">
                    <div class="error-icon">⚠️</div>
                    <h3>News Fetch Failed</h3>
                    <p>Error: {news_result.get('error', 'Unknown error')}</p>
                    <p>Connection: {news_result.get('connection', 'NO')}</p>
                    <small>Please check your internet connection and API key.</small>
                </div>
                '''
                
                return jsonify({
                    'success': True,
                    'html': error_html,
                    'type': 'error'
                })
        
        else:
            # Any other message → friendly response
            response_html = f'''
            <div class="ai-response">
                <div class="ai-avatar">🤖</div>
                <div class="ai-content">
                    <strong>Daybringer News:</strong> Hi! I'm a news-only assistant. 
                    Just type something like "news", "latest news", "tech news", or "headlines" to see the latest stories.
                </div>
            </div>
            '''
            
            return jsonify({
                'success': True,
                'html': response_html,
                'type': 'info'
            })
        
    except Exception as e:
        error_html = f'''
        <div class="error-response">
            <div class="error-icon">💥</div>
            <h3>System Error</h3>
            <p>{str(e)}</p>
        </div>
        '''
        
        return jsonify({
            'success': False,
            'html': error_html,
            'error': str(e)
        })

@app.route('/api/news')
def get_news_api():
    """Direct news API endpoint"""
    category = request.args.get('category', '')
    country = request.args.get('country', 'us')
    query = request.args.get('q', '')
    
    news_result = news_fetcher.fetch_news(
        category="everything" if query else "top-headlines",
        country=country,
        query=query if query else None
    )
    
    return jsonify(news_result)

@app.route('/api/status')
def status():
    """System status endpoint"""
    news_test = news_fetcher.fetch_news()
    
    return jsonify({
        'openai_enabled': False,
        'news_api': {
            'configured': bool(news_api_key),
            'connection': news_test.get('connection', 'NO'),
            'status': news_test.get('status', 'error')
        },
        'system': 'operational',
        'timestamp': datetime.now().isoformat()
    })

# ====== ADMIN ENDPOINTS ======

@app.route('/api/admin/status')
def admin_status():
    """Get current admin settings"""
    status_data = admin_manager.get_status()
    return jsonify(status_data)

@app.route('/api/admin/spam-protection', methods=['POST'])
def admin_toggle_spam():
    """Toggle spam protection on/off"""
    try:
        data = request.json
        enabled = data.get('enabled', True)
        
        admin_manager.toggle_spam_protection(enabled)
        
        # Sync with spam protector
        if spam_protector:
            spam_protector.enabled = enabled
        
        return jsonify({
            'success': True,
            'message': f'Spam protection {"enabled" if enabled else "disabled"}',
            'spam_protection_enabled': enabled
        })
    except Exception as e:
        print(f"[ADMIN] Error toggling spam protection: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/admin/whitelist', methods=['DELETE'])
def admin_remove_whitelist():
    """Remove IP from whitelist"""
    try:
        data = request.json
        ip_address = data.get('ip', '')
        
        if not ip_address:
            return jsonify({'success': False, 'error': 'No IP provided'}), 400
        
        admin_manager.remove_from_whitelist(ip_address)
        
        # Sync with spam protector
        if spam_protector:
            spam_protector.whitelist = admin_manager.whitelist
        
        return jsonify({
            'success': True,
            'message': f'IP {ip_address} removed from whitelist',
            'whitelist': list(admin_manager.whitelist)
        })
    except Exception as e:
        print(f"[ADMIN] Error removing from whitelist: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/admin/whitelist/clear', methods=['POST'])
def admin_clear_whitelist():
    """Clear all whitelisted IPs"""
    try:
        admin_manager.clear_whitelist()
        
        # Sync with spam protector
        if spam_protector:
            spam_protector.whitelist = admin_manager.whitelist
        
        return jsonify({
            'success': True,
            'message': 'Whitelist cleared',
            'whitelist': list(admin_manager.whitelist)
        })
    except Exception as e:
        print(f"[ADMIN] Error clearing whitelist: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/admin/whitelist/add', methods=['POST'])
def admin_add_whitelist():
    """Add IP to whitelist"""
    try:
        data = request.json
        ip_address = data.get('ip', '')
        
        if not ip_address:
            return jsonify({'success': False, 'error': 'No IP provided'}), 400
        
        admin_manager.add_to_whitelist(ip_address)
        
        # Sync with spam protector
        if spam_protector:
            spam_protector.whitelist = admin_manager.whitelist
        
        return jsonify({
            'success': True,
            'message': f'IP {ip_address} added to whitelist',
            'whitelist': list(admin_manager.whitelist)
        })
    except Exception as e:
        print(f"[ADMIN] Error adding to whitelist: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚀 DAYBRINGER ULTIMATE - READY")
    print("=" * 60)
    print(f"News API: {'✓ ENABLED' if news_api_key else '✗ DISABLED'}")
    print(f"Server: http://localhost:5001")
    print("HTTPS: ", end="")
    
    if ssl_context:
        print("🔐 ENABLED - Use https://localhost:5001")
    else:
        print("ℹ️ DISABLED - Use http://localhost:5001")
    
    print("\nEndpoints:")
    print("  GET  /                 - News dashboard")
    print("  POST /chat             - Chat (news-only)")
    print("  GET  /api/news         - Raw news data")
    print("  GET  /api/status       - System status")
    print("\n" + "=" * 60)
    
    # 🔹 5. Modified the server start line
    socketio.run(
        app,
        debug=True,
        port=5001,
        host='0.0.0.0',
        ssl_context=ssl_context
    )