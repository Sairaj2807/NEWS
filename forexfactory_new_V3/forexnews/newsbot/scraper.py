# newsbot/scraper.py
import json
from datetime import datetime
import pytz
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, "news.json")

def fetch_forex_news():
    NEWS_URL = "https://www.forexfactory.com/news"
    DRIVER_PATH = r"root\Webdrivers\chromedriver.exe"  # update path if needed

    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--log-level=3')

    driver = webdriver.Chrome(service=Service(DRIVER_PATH), options=options)

    try:
        driver.get(NEWS_URL)
        try:
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "li.flexposts__story"))
            )
        except:
            print("⚠️ ForexFactory took too long to load. Skipping.")
            return []

        stories = driver.find_elements(By.CSS_SELECTOR, "li.flexposts__story")

        IST = pytz.timezone('Asia/Kolkata')
        now = datetime.now(IST)
        curr_date = now.strftime("%d-%m-%Y")
        curr_time = now.strftime("%H:%M:%S")

        news_list = []
        count = 0

        for story in stories:
            try:
                # Only accept medium or high impact
                classes = story.get_attribute("class")
                if "flexposts__story--medium" not in classes and "flexposts__story--high" not in classes:
                    continue

                # Extract title
                title_elem = story.find_element(By.CSS_SELECTOR, ".flexposts__story-title a")
                title = title_elem.text.strip()

                # Extract source (as clickable link)
                source_elem = story.find_element(By.CSS_SELECTOR, ".flexposts__caption a")
                source_text = source_elem.get_attribute("data-source").strip()
                source_url = source_elem.get_attribute("href")

                news_item = {
                    "title": title,
                    "source": f"[{source_text}]({source_url})"  # ✅ clickable markdown link
                }

                news_list.append(news_item)

                count += 1
                if count >= 20:  # only first 10 results
                    break

            except Exception as e:
                print(f"⚠️ Skipping story due to error: {e}")

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "scraped_on_date": curr_date,
                "scraped_on_time": curr_time,
                "total_news": len(news_list),
                "news": news_list
            }, f, ensure_ascii=False, indent=4)

        return news_list

    finally:
        driver.quit()
