import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from dotenv import load_dotenv

load_dotenv()

class SheetsClient:
    def __init__(self):
        self.spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets']
        
        # Support credentials from file (local) or env var (Render/Docker)
        creds_json = os.getenv("GOOGLE_CREDENTIALS_JSON")
        if creds_json:
            # Running on Render: credentials are passed as a JSON string env var
            info = json.loads(creds_json)
            self.creds = service_account.Credentials.from_service_account_info(info, scopes=self.scopes)
        else:
            # Running locally: credentials from a file
            creds_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "credentials.json")
            self.creds = service_account.Credentials.from_service_account_file(creds_file, scopes=self.scopes)
        
        self.service = build('sheets', 'v4', credentials=self.creds)
        self.sheet = self.service.spreadsheets()

    def get_values(self, range_name):
        result = self.sheet.values().get(
            spreadsheetId=self.spreadsheet_id, range=range_name).execute()
        return result.get('values', [])

    def append_row(self, range_name, values):
        body = {'values': [values]}
        result = self.sheet.values().append(
            spreadsheetId=self.spreadsheet_id, range=range_name,
            valueInputOption='RAW', body=body).execute()
        return result

    def update_row(self, range_name, values):
        body = {'values': [values]}
        result = self.sheet.values().update(
            spreadsheetId=self.spreadsheet_id, range=range_name,
            valueInputOption='RAW', body=body).execute()
        return result

    def find_row_by_task_name(self, task_name, range_name="Sheet1!A:A"):
        values = self.get_values(range_name)
        for i, row in enumerate(values):
            if row and row[0].lower() == task_name.lower():
                return i + 1  # 1-indexed for Sheets
        return None
