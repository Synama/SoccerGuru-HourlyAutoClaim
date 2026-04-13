from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import re
import random

def parse_time_to_seconds(time_str):
    hours, minutes, seconds = 0, 0, 0
    h_match = re.search(r'(\d+)h', time_str)
    m_match = re.search(r'(\d+)m', time_str)
    s_match = re.search(r'(\d+)s', time_str)
    if h_match: hours = int(h_match.group(1))
    if m_match: minutes = int(m_match.group(1))
    if s_match: seconds = int(s_match.group(1))
    return (hours * 3600) + (minutes * 60) + seconds

# 1. Setup Chrome WebDriver
options = webdriver.ChromeOptions()

# Your dedicated bot profile
options.add_argument(r"user-data-dir=C:\SoccerBotProfile") 

# --- STEALTH SETTINGS ---
# a. This removes the "controlled by automated software" banner
options.add_experimental_option("excludeSwitches", ["enable-automation"])

# b. This hides the navigator.webdriver flag from the website
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(options=options)

# --- MISSING LINES RESTORED: Navigate to the website ---
website_url = "https://soccerguru.live/dashboard"
driver.get(website_url)

# 3. Manual Login Pause
#print("Browser opened. You have 60 seconds to log in to Discord/SoccerGuru.")
#print("The bot will remember your login for all future runs!")
#time.sleep(10)

# XPaths
claim_button_xpath = '//*[@id="main-content"]/div/div/div/div[3]/div/div[1]/div[1]/div[2]'
timer_xpath = '//*[@id="main-content"]/div/div/div/div[3]/div/div[1]/div[1]/div[3]/span'

# 4. The Automation Loop
while True:
    print("\n--- Checking Status ---")
    driver.refresh()
    time.sleep(5) # Let the page load
    
    try:
        # STEP A: Check if the timer is there
        timer_element = driver.find_element(By.XPATH, timer_xpath)
        timer_text = timer_element.text
        
        if timer_text:
            wait_seconds = parse_time_to_seconds(timer_text)
            print(f"Timer found: {timer_text}.")
            
            # Add a 10-second buffer to make sure the server catches up
            total_wait = wait_seconds + 3 
            print(f"Sleeping for {total_wait} seconds...")
            time.sleep(total_wait)
            
            # After sleeping, refresh the page so the button becomes clickable
            driver.refresh()
            time.sleep(5)
            
    except NoSuchElementException:
        # If the timer isn't found, it usually means the claim is ready!
        print("No timer visible. Proceeding to check for claim button.")

    try:
        # STEP B: Try to click the claim button
        claim_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, claim_button_xpath))
        )
        
        # Random Delay
        random_delay = random.randint(5, 35)
        print(f"Claim is ready! Waiting a random {random_delay} seconds before clicking to mimic human behavior...")
        time.sleep(random_delay)

        # Click the button
        claim_button.click()
        print("✅ Reward claimed successfully at", time.strftime("%H:%M:%S"))
        
        # Wait a few seconds for the site to register the claim
        time.sleep(10)

        # --- NEW: Explicitly reload the dashboard ---
        print("Reloading the dashboard website for the next cycle...")
        driver.get(website_url)
        time.sleep(5) # Give it a few seconds to load before the loop restarts
        
    except TimeoutException:
        print("⚠️ Could not click the claim button. Refreshing the page to try again...")
        time.sleep(2) 
        continue