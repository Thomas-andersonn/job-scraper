# Use the official Microsoft Playwright image with Python
# This image comes with all necessary system dependencies and browsers pre-installed
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers (even if pre-installed, good to ensure version match)
RUN playwright install chromium

# Copy the rest of the application code
COPY app.py .

# Expose the port Cloud Run will use
# Cloud Run sets the PORT environment variable
ENV PORT=8080
EXPOSE 8080

# Run the web server on container startup
# We use gunicorn for production or just python if using a simple server
CMD ["python", "app.py"]
