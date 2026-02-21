import os
import time
import requests
import json
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# Local modules
import license_check
import hasher
import blur_check

# --- CONFIG ---
TARGET_COUNT = 500
SAVE_FOLDER = "transport_tickets"
SEARCH_QUERIES = [
    "official train ticket pdf",
    "bus ticket receipt india",
    "metro smart card balance slip",
    "ferry booking confirmation",
    "flight e-ticket itinerary",
    "greyhound bus ticket",
    "amtrak ticket stub",
    "irctc ticket print",
    "redbus ticket invoice",
    "uber trip receipt email",
    "ola ride bill"
]

if not os.path.exists(SAVE_FOLDER):
    os.makedirs(SAVE_FOLDER)

def get_driver():
    options = Options()
    options.add_argument("--headless") # Run in background
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def scrape_high_res():
    driver = get_driver()
    img_count = 0
    dup_filter = hasher.DuplicateFilter()
    
    try:
        # Loop through queries until we hit target count
        while img_count < TARGET_COUNT:
            for query in SEARCH_QUERIES:
                if img_count >= TARGET_COUNT: break
                
                print(f"🔍 Searching: {query} (Current Count: {img_count})")
                try:
                    driver.get(f"https://www.bing.com/images/search?q={query}&qft=+filterui:imagesize-large")
                    time.sleep(2)

                    # Scroll
                    for _ in range(5):
                        driver.execute_script("window.scrollBy(0, 2000);")
                        time.sleep(1)

                    results = driver.find_elements(By.CSS_SELECTOR, "a.iusc")
                    
                    for res in results:
                        if img_count >= TARGET_COUNT: break
                        
                        try:
                            m = res.get_attribute("m")
                            if not m: continue
                            
                            metadata = json.loads(m)
                            high_res_url = metadata.get("murl")
                            
                            if not high_res_url: continue

                            # 1. License Check
                            if not license_check.is_allowed_by_robots(high_res_url):
                                print(f"🚫 Blocked by robots.txt: {high_res_url[:40]}...")
                                continue
                            
                            # 2. Download content
                            try:
                                headers = {'User-Agent': 'Mozilla/5.0'}
                                img_data = requests.get(high_res_url, headers=headers, timeout=10).content
                            except Exception:
                                continue

                            # 3. Validation
                            if len(img_data) < 40000: # < 40KB
                                continue
                                
                            # 4. Duplicate Check
                            if dup_filter.is_duplicate(img_data):
                                print("🔁 Duplicate found, skipping.")
                                continue

                            # 5. Blur Check
                            if blur_check.is_blurry(img_data, threshold=100.0):
                                print("⚠️ Blurry image, skipping.")
                                continue

                            # Save
                            ext = "jpg" # default
                            if high_res_url.lower().endswith(".png"): ext = "png"
                            elif high_res_url.lower().endswith(".jpeg"): ext = "jpeg"
                            
                            file_path = os.path.join(SAVE_FOLDER, f"ticket_{img_count}.{ext}")
                            with open(file_path, 'wb') as f:
                                f.write(img_data)
                                
                            img_count += 1
                            print(f"✅ Saved {img_count}/{TARGET_COUNT}: {file_path}")
                            
                        except Exception as e:
                            continue
                            
                except Exception as e:
                    print(f"Error processing query {query}: {e}")
                    continue
            
            # Break if we've cycled through all queries and still haven't found enough
            # Or add logic to retry or expand queries if needed. For now, we break to avoid infinite loop if no images found.
            # But let's allow at least one pass.
            if img_count < TARGET_COUNT:
                print("⚠️ Warning: Could not reach target count with current queries.")
                break

    finally:
        driver.quit()
        print(f"🏁 Done! Collected {img_count} images.")

if __name__ == "__main__":
    scrape_high_res()