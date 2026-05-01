import feedparser
import datetime
import logging
import telebot
import os

# Setup logging
log_path = os.path.expanduser("~/ai_news_debug.log")

logging.basicConfig(
    filename=log_path,
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Set your Telegram bot token and chat ID
TOKEN = "".join(os.getenv("TELEGRAM_TOKEN", "").split())
CHAT_ID = "".join(os.getenv("TELEGRAM_CHAT_ID", "").split())
bot = telebot.TeleBot(TOKEN)

# Function to fetch AI news from RSS feeds

def fetch_ai_news():
    rss_feeds = [
        'https://openai.com/news/rss.xml',
        'https://venturebeat.com/feed/',
        'https://research.google/blog/rss/',
        'https://www.technologyreview.com/feed/',
        'https://the-decoder.com/feed/',
    ]
    news_list = []

    for feed in rss_feeds:
        logging.info(f'Fetching from {feed}')  # Log the feed being fetched
        parsed_feed = feedparser.parse(feed)
        entries_found = len(parsed_feed.entries)
        logging.info(f'Entries found in {feed}: {entries_found}')  # Log the number of entries found

        if entries_found:
            for entry in parsed_feed.entries[:3]:
                news_list.append({
                    'title': entry.title,
                    'link': entry.link,
                    'source': feed,
                    'published': entry.published,
                })
        else:
            logging.info(f'No entries found in {feed}')  # Log if no entries found

    return news_list

# Function to summarize news

def summarize_news(news):
    summary = '🧠 Latest AI News Summary\n'
    date_today = datetime.datetime.now().strftime('%Y-%m-%d')
    summary += f'📅 Date: {date_today}\n\n'

    for idx, article in enumerate(news, 1):
        summary += f"{idx}. 🧠 {article['title']}\n"
        summary += f"🔗 {article['link']}\n"
        summary += f"📅 {article['published']}\n\n"

    return summary

# Function to send the summary via Telegram

def send_summary(summary):
    max_length = 4000
    for i in range(0, len(summary), max_length):
        bot.send_message(chat_id=CHAT_ID, text=summary[i:i+max_length])

# Main function to run the collector and send summary

def main():
    news = fetch_ai_news()
    if news:
        summary = summarize_news(news)
        # Save output to ~/ai_news_summary.txt
        with open('/Users/sultanalshehri/ai_news_summary.txt', 'w') as f:
            f.write(summary)
        logging.info('Daily AI news summary saved successfully.')
        send_summary(summary)
    else:
        logging.info('No news found.')
        bot.send_message(chat_id=CHAT_ID, text='No news found today.')

if __name__ == '__main__':
    main()
