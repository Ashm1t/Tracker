# Startup Goal Agent Setup Guide

This bot allows you to manage your startup goals in Google Sheets using Telegram.

## Pre-requisites

1. **Telegram Bot**:
   - Create a bot via [@BotFather](https://t.me/botfather).
   - Copy the Token and paste it into `.env` as `TELEGRAM_BOT_TOKEN`.

2. **Google Sheets API**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/).
   - Create a new project.
   - Enable "Google Sheets API".
   - Go to "Credentials" -> "Create Credentials" -> "Service Account".
   - Create a Key (JSON) and save it as `credentials.json` in this folder.
   - **Important**: Open your Google Sheet, click "Share", and add the email from your service account JSON as an editor.

3. **Gemini API**:
   - Get an API key from [Google AI Studio](https://aistudio.google.com/).
   - Paste it into `.env` as `GEMINI_API_KEY`.

4. **Environment Variables**:
   - Update `.env` with your `GOOGLE_SHEET_ID` (found in the URL).

## Installation

```bash
pip install -r requirements.txt
```

## Running the Bot

```bash
python bot.py
```

## Running 24/7 (Deployment)

To keep the bot running indefinitely, we recommend using a process manager or containerization.

### Option 1: PM2 (Recommended for VPS)
1. Install PM2: `npm install pm2 -g`
2. Start the bot: `pm2 start ecosystem.config.json`
3. Save the process: `pm2 save`
4. Set to start on boot: `pm2 startup`

### Option 2: Docker (Recommended for Cloud Hosting)
1. Build the image: `docker build -t goal-bot .`
2. Run the container: `docker run -d --env-file .env --name goal-bot-container goal-bot`

### Option 3: Use a Cloud Provider
You can host this for free or low-cost on:
- **Render**: Connect your GitHub repo, select "Background Worker", and it will automatically deploy using the Dockerfile.
- **Railway**: Similar to Render, very easy setup.
- **DigitalOcean**: Use a $4-6/mo Droplet and run via PM2.
