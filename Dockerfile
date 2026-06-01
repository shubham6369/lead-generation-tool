# Use the official Python image
FROM python:3.10-slim

# Install system dependencies for Playwright and Chromium
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Copy dependency definition
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browser and system library dependencies
RUN playwright install chromium
RUN playwright install-deps chromium

# Copy app files
COPY . .

# Expose port (dynamic port mapping will be used on Render/Heroku)
EXPOSE 5000

# Start Flask app
CMD ["python", "app.py"]
