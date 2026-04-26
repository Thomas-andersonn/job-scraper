#!/usr/bin/env python3
"""Web server wrapper for the AI scraper, designed for Cloud Run."""

import json
import os
import sys
from flask import Flask, jsonify
from playwright.sync_api import sync_playwright
import google.generativeai as genai

app = Flask(__name__)

def scrape_jobs_with_ai():
    url = "https://careers.microsoft.com/us/en/search-results"
    
    # Get API key from environment variable
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable not set.")
        return None
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')

    with sync_playwright() as p:
        # Launch browser in headless mode
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        print(f"Navigating to {url}...")
        page.goto(url)
        
        print("Waiting for content to load...")
        page.wait_for_timeout(5000) # Wait for content to load
        
        # Hybrid approach: extract list items to save tokens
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
        return None

@app.route('/')
def run_scraper():
    print("Received request to run scraper...")
    jobs = scrape_jobs_with_ai()
    if jobs is not None:
        return jsonify(jobs)
    else:
        return jsonify({"error": "Failed to extract jobs or missing API key"}), 500

if __name__ == "__main__":
    # Cloud Run sets the PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
