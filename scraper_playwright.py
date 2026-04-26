#!/usr/bin/env python3
"""A web scraper for job listings using Playwright to handle dynamic content.

This script is intended to be run locally on your laptop.
"""

import sys
try:
    from playwright.sync_api import sync_playwright
    from bs4 import BeautifulSoup
except ImportError:
    print("Error: Missing dependencies. Please install 'playwright' and 'beautifulsoup4' using pip:")
    print("pip install playwright beautifulsoup4")
    print("After installing, you also need to install the browsers for Playwright:")
    print("playwright install")
    sys.exit(1)

def scrape_google_jobs():
    url = "https://careers.google.com/jobs/results/"
    
    with sync_playwright() as p:
        # Launch a headless browser
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        
        # Wait for the job listings to load. 
        # You might need to inspect the page to find a good selector.
        # Example: waiting for a div with class 'job-results' or similar.
        # For now, we'll wait for a bit or use a generic wait.
        print("Waiting for content to load...")
        page.wait_for_timeout(5000) # Wait for 5 seconds (crude but works for testing)
        
        # Get the rendered HTML content
        html = page.content()
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        jobs = []
        
        print("Parsing content...")
        # Using selectors identified by browser subagent
        job_cards = soup.find_all('li')
        
        for card in job_cards:
             title_el = card.find('h2')
             location_el = card.find(class_='r0vSHe')
             link_el = card.find('a', class_='WpHeLc')
             
             if title_el:
                 title = title_el.text.strip()
                 location = location_el.text.strip() if location_el else "N/A"
                 link = link_el['href'] if link_el else "N/A"
                 jobs.append({'title': title, 'location': location, 'link': link})
        
        browser.close()
        
        return jobs

def main():
    print("Starting Playwright scraper...")
    jobs = scrape_google_jobs()
    print(f"Found {len(jobs)} potential job elements (using placeholder selectors).")
    for job in jobs:
        print(job)
    
    print("\nNote: You likely need to inspect the page at https://careers.google.com/jobs/results/")
    print("and update the selectors in scrape_google_jobs() to match the actual DOM.")

if __name__ == "__main__":
    main()
