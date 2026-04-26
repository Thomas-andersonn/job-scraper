# Job Scraper

This directory contains templates for web scrapers to gather job listings.

## Local Execution (On your laptop)

See previous sections for instructions on running `scraper.py`, `scraper_playwright.py`, and `scraper_ai.py` locally.

## Cloud Deployment (Google Cloud Run)

To run this periodically and connect it to Make.com or n8n, you can deploy it as a web service on Google Cloud Run.

### Files for Cloud Deployment

*   `Dockerfile`: Defines the container environment (includes Playwright and browsers).
*   `app.py`: A Flask web server that runs the scraper when requested.
*   `requirements.txt`: Dependencies for the container.

### Steps to Deploy

1.  **Build and Push Docker Image**:
    You need to build the Docker image and push it to Google Artifact Registry.
    ```bash
    gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/job-scraper .
    ```

2.  **Deploy to Cloud Run**:
    ```bash
    gcloud run deploy job-scraper \
      --image gcr.io/YOUR_PROJECT_ID/job-scraper \
      --platform managed \
      --allow-unauthenticated \
      --set-env-vars GEMINI_API_KEY="your_api_key_here"
    ```
    *Note: `--allow-unauthenticated` is for testing. For production, you should secure it and use authentication in Make/n8n.*

3.  **Connect to Make/n8n**:
    *   Cloud Run will give you a URL.
    *   In Make or n8n, create a schedule trigger.
    *   Add an HTTP request node to call the Cloud Run URL.
    *   Receive the JSON data and use a Google Docs node to save it.
