import requests
import time
from datetime import datetime
from bs4 import BeautifulSoup

# === CONFIG ===
BOT_TOKEN = "8550425773:AAH9yTcrwRAkWLK5hhwZzYknLmmKaxh0kmI"
CHAT_ID = "7776407398"

SEARCH_KEYWORDS = [
    "Angular Developer",
    "Full Stack .NET Developer",
    "Dotnet Developer",
    "Frontend Developer"
]
LOCATION = "Chennai"

# Time between checks (in seconds)
CHECK_INTERVAL = 3600   # every hour

# Keep track of sent jobs to avoid duplicates
sent_jobs = set()

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "disable_web_page_preview": True}
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("Error sending message:", e)

def get_naukri_jobs(keyword, location):
    query = f"{keyword.replace(' ', '-')}-jobs-in-{location}"
    url = f"https://www.naukri.com/{query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")

    jobs = []
    for card in soup.select(".srp-jobtuple-wrapper"):
        title_elem = card.select_one(".title")
        company_elem = card.select_one(".subTitle")
        date_elem = card.select_one(".job-post-day")
        link_elem = card.select_one("a.title")

        if not (title_elem and link_elem and date_elem):
            continue

        title = title_elem.get_text(strip=True)
        company = company_elem.get_text(strip=True) if company_elem else "N/A"
        date_posted = date_elem.get_text(strip=True)
        link = link_elem["href"]

        if "Today" in date_posted or "hour" in date_posted.lower():
            jobs.append((title, company, link, date_posted))
    return jobs

def main():
    print("🚀 Job alert bot started...")
    while True:
        for keyword in SEARCH_KEYWORDS:
            jobs = get_naukri_jobs(keyword, LOCATION)
            for title, company, link, date_posted in jobs:
                if link not in sent_jobs:
                    msg = f"📢 *{title}*\n🏢 {company}\n📍 {LOCATION}\n🕒 {date_posted}\n🔗 {link}"
                    send_telegram(msg)
                    sent_jobs.add(link)
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
