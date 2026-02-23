# 📖 Google Sheets API: The Complete Setup Guide

Setting up the Google Sheets API can be tricky the first time. Follow these exact steps to get your bot connected.

## Part 1: Get your Credentials (`credentials.json`)

1. **Go to the Console**: Open the [Google Cloud Console](https://console.cloud.google.com/).
2. **Create a Project**: 
   - Click the project dropdown (top left) -> **New Project**. 
   - Name it "Startup Goal Bot" and click **Create**.
3. **Enable the API**:
   - In the search bar at the top, type "Google Sheets API".
   - Click it, then click the blue **ENABLE** button.
4. **Create a Service Account**:
   - Go to **APIs & Services** > **Credentials**.
   - Click **+ CREATE CREDENTIALS** at the top -> **Service Account**.
   - Name it "Sheets Bot", click **CREATE AND CONTINUE**, then click **DONE**.
5. **Generate the JSON Key**:
   - In the "Service Accounts" list, click the email of the account you just created.
   - Go to the **KEYS** tab.
   - Click **ADD KEY** -> **Create new key**.
   - Select **JSON** and click **CREATE**.
   - **Rename this file** to `credentials.json` and move it into your `galactic-singularity` folder.

---

## Part 2: Connect your Spreadsheet

1. **Share the Sheet**:
   - Open your Google Sheet in your browser.
   - Click the big **Share** button (top right).
   - Look inside your `credentials.json` for the `"client_email"` (it looks like `sheets-bot@project-id.iam.gserviceaccount.com`).
   - **Copy that email** and paste it into the Share box.
   - Give it **Editor** access and click **Send**.
2. **Get the Spreadsheet ID**:
   - Look at the URL of your sheet: `https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvXdBAnjwJPq+/edit`
   - The ID is the long string between `/d/` and `/edit/`. In this example, it is `1BxiMVs0XRA5nFMdKvXdBAnjwJPq+`.
   - Copy this ID into your `.env` file as `GOOGLE_SHEET_ID`.

---

## Part 3: Verify the Sheet Schema

Make sure your Google Sheet's first sheet is named **Sheet1** and has these columns (optional but recommended):
- **Column A**: Task Name
- **Column B**: Status
- **Column C**: Assignee
- **Column D**: Priority

---

### Still stuck?
If you see an error like `403 Permission Denied`, it almost always means you forgot to **Share** the sheet with the Service Account email!
