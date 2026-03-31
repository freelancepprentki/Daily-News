import os
import feedparser
import telegram
from google import genai
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

def get_content(entry):
    if hasattr(entry, "summary"):
        return entry.summary
    elif hasattr(entry, "content"):
        return entry.content
    else:
        return ""

def fetch_rss():
    cutoff = datetime.now(timezone.utc) - timedelta(days=1)
    
    feeds = [
        feedparser.parse("https://stratechery.com/feed/"),
        feedparser.parse("https://tldr.tech/engineering/rss"),
        feedparser.parse("https://blog.pragmaticengineer.com/rss/"),
        feedparser.parse("https://feed.infoq.com/ai-ml-data-eng"),
        feedparser.parse("https://hbr.org/topic/technology/feed"),
        feedparser.parse("https://jack-clark.net/feed/")
    ]
    
    recent_entries = []
    
    for feed in feeds:
        for entry in feed.entries:
            published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            if published > cutoff:
                recent_entries.append({
                    "title": entry.title,
                    "summary": get_content(entry)
                })
    
    return recent_entries

def AI_Summarize(articles):
    client = genai.Client()
    prompt = ""
    for article in articles:
        prompt += f"{article['title']}\n{article['summary']}\n\n"
    response = client.models.generate_content(
        model = "gemini-2.5-flash",
        contents = f"""Your task is to give a daily breakdown of the most important information for a contractor in the AI automation space, using the articles provided below.
        This is the final output, so make sure it is formatted correctly for a telegram message. Don't use * symbols in the message.

        These are the articles for today:
        {prompt}
        """
    )
    return response.text

def SendTelegram(summary_text):
    import asyncio
    bot = telegram.Bot(token=TELEGRAM_BOT_TOKEN)
    asyncio.run(bot.send_message(chat_id="8572339127", text=summary_text))

articles = fetch_rss()

if not articles:
    final_summary = "There were no news for today."
else:
    final_summary = AI_Summarize(articles)

SendTelegram(final_summary)