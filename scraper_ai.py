#!/usr/bin/env python3
"""A web scraper for job listings using Playwright and Gemini AI.

This script is intended to be run locally on your laptop.
"""

import json
import os
import sys
try:
    from playwright.sync_api import sync_playwright
    import google.generativeai as genai
except ImportError:
    print("Error: Missing dependencies. Please install them using pip:")
    print("pip install playwright google-generativeai")
    print("And remember to install playwright browsers: playwright install")
    sys.exit(1)

def scrape_jobs_with_ai():
    url = "https://careers.microsoft.com/us/en/search-results"
    
    # Get API key from environment variable
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable not set.")
        print("Please set it before running the script:")
        print("export GEMINI_API_KEY=\"your_actual_api_key\"")
        sys.exit(1)
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        
        print("Waiting for content to load...")
        page.wait_for_timeout(5000) # Wait for content to load
        
        # Get the HTML of list items to reduce token usage
        list_items = page.query_selector_all('li')
        content = ""
        for item in list_items:
             content += item.inner_html() + "\n---\n"
        
        browser.close()
        
    prompt = f"""
    You are a data extraction expert. 
    Extract all job listings from the following HTML content.
    For each job, extract:
    - Title
    - Location
    - Link (Extract the full URL or relative path from the href attribute of the job link)
    
    Return the result strictly as a JSON array of objects. Do not include any other text or markdown formatting outside the JSON.
    
    HTML Content:
    {content}
    """
    
    print("Sending content to Gemini for extraction...")
    try:
        response = model.generate_content(prompt)
        text = response.text
        
        # Clean up potential markdown code blocks in response
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0].strip()
        elif "```" in text:
             text = text.split("```")[1].strip()
             
        jobs = json.loads(text)
        return jobs
    except Exception as e:
        print(f"Failed to parse AI response: {e}")
        if 'response' in locals() and response.text:
             print("Raw Response:", response.text)
        return []

def main():
    print("Starting AI-powered scraper...")
    jobs = scrape_jobs_with_ai()
    print(f"\nFound {len(jobs)} jobs.")
    for job in jobs:
        print(json.dumps(job, indent=2))

if __name__ == "__main__":
    main()
