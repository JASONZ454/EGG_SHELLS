# daybringer_free.py
import feedparser
import requests
import json
from datetime import datetime
import os

class DaybringerFree:
    """100% FREE News & Weather Assistant"""
    
    def __init__(self):
        # RSS feeds (NO API KEYS NEEDED!)
        self.news_feeds = {
            "general": "http://feeds.bbci.co.uk/news/rss.xml",
            "technology": "https://feeds.feedburner.com/TechCrunch/",
            "business": "https://feeds.feedburner.com/businessinsider",
            "sports": "http://feeds.bbci.co.uk/sport/rss.xml",
            "entertainment": "https://feeds.feedburner.com/thr/news",
            "science": "https://feeds.feedburner.com/sciencealert-latestnews",
            "gaming": "https://www.pcgamer.com/rss/"
        }
        
        # Weather from free API (no key needed for basic)
        self.weather_url = "https://wttr.in/{location}?format=j1"
    
    def get_news(self, category="general"):
        """Get FREE news from RSS feeds"""
        if category not in self.news_feeds:
            category = "general"
        
        try:
            feed = feedparser.parse(self.news_feeds[category])
            
            if not feed.entries:
                return f"No {category} news found"
            
            formatted = f"📰 **{category.upper()} NEWS**\n\n"
            
            for i, entry in enumerate(feed.entries[:5], 1):
                title = entry.get("title", "No title").replace("&quot;", '"')
                link = entry.get("link", "")
                published = entry.get("published", "")[:16] if "published" in entry else ""
                
                formatted += f"{i}. **{title}**\n"
                if published:
                    formatted += f"   📅 {published}\n"
                formatted += "\n"
            
            return formatted
            
        except Exception as e:
            return f"Error fetching news: {str(e)}"
    
    def get_weather(self, location="San Francisco"):
        """Get FREE weather data"""
        try:
            # Use wttr.in (free weather service)
            url = f"https://wttr.in/{location}?format=j1"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Extract weather info
                current = data.get("current_condition", [{}])[0]
                temp_c = current.get("temp_C", "N/A")
                temp_f = current.get("temp_F", "N/A")
                desc = current.get("weatherDesc", [{}])[0].get("value", "N/A")
                humidity = current.get("humidity", "N/A")
                wind = current.get("windspeedKmph", "N/A")
                
                formatted = f"🌤️ **Weather in {location}**\n\n"
                formatted += f"• Temperature: {temp_c}°C ({temp_f}°F)\n"
                formatted += f"• Conditions: {desc}\n"
                formatted += f"• Humidity: {humidity}%\n"
                formatted += f"• Wind: {wind} km/h\n\n"
                
                # Add emoji based on conditions
                if "rain" in desc.lower():
                    formatted += "☔ **Rain Advisory:** Carry an umbrella!\n"
                elif int(temp_c) > 25:
                    formatted += "🥵 **Hot:** Stay hydrated!\n"
                elif int(temp_c) < 10:
                    formatted += "🧥 **Cold:** Dress warmly!\n"
                else:
                    formatted += "✅ **Good conditions for outdoor activities!**\n"
                
                return formatted
            else:
                return f"Could not fetch weather for {location}"
                
        except Exception as e:
            return f"Weather error: {str(e)}"
    
    def process_command(self, command):
        """Process user commands"""
        cmd = command.lower().strip()
        
        if "news" in cmd:
            # Extract category
            category = "general"
            for cat in ["tech", "technology", "business", "sports", "gaming", "entertainment", "science"]:
                if cat in cmd:
                    category = cat
                    break
            return self.get_news(category)
        
        elif "weather" in cmd:
            # Extract location
            location = "San Francisco"
            if "in " in cmd:
                location = cmd.split("in ")[1].split()[0]
            elif "for " in cmd:
                location = cmd.split("for ")[1].split()[0]
            return self.get_weather(location)
        
        elif "hello" in cmd or "hi" in cmd:
            return "Hello! I'm Daybringer AI (Free Version)! I can give you:\n• Latest news\n• Weather forecasts\n• All 100% FREE!\n\nTry: 'news' or 'weather in London'"
        
        elif "help" in cmd:
            return """**Daybringer AI - Free Commands:**
            
• `news` - General headlines
• `tech news` - Technology news  
• `business news` - Business updates
• `sports news` - Sports headlines
• `gaming news` - Gaming news
• `weather [city]` - Weather forecast
• `weather in Tokyo` - Specific city

**Example:**
- "tech news"
- "weather in London"
- "gaming news"

No API keys needed! Everything is free!"""
        
        else:
            return "I'm Daybringer Free AI! I can get you news and weather.\nTry: 'news' or 'weather in [city]'"

# Test it
if __name__ == "__main__":
    ai = DaybringerFree()
    
    print("=" * 50)
    print("🌅 DAYBRINGER AI - FREE VERSION")
    print("=" * 50)
    print("\nTesting...\n")
    
    # Test news
    print(ai.get_news("technology"))
    print("\n" + "=" * 30 + "\n")
    
    # Test weather
    print(ai.get_weather("London"))
    
    print("\n" + "=" * 50)
    print("✅ READY! Run as web app!")
    print("=" * 50)