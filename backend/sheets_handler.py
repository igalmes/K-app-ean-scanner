import os
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SheetsHandler:
    def __init__(self):
        self.credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
        self.sheet_id = os.getenv("GOOGLE_SHEET_ID", "")
        self.sheet_name = os.getenv("GOOGLE_SHEET_NAME", "Sheet1")
        self.client = None
        self.spreadsheet = None
        self.sheet = None
        
        # In-memory database for demo/fallback mode
        self.demo_mode = False
        self.demo_db: List[Dict[str, Any]] = []
        
        self._initialize_connection()

    def _initialize_connection(self):
        """Attempts to connect to Google Sheets, falls back to demo mode if credentials are missing."""
        if not os.path.exists(self.credentials_path):
            logger.warning(
                f"Google credentials file not found at '{self.credentials_path}'. "
                "Running in DEMO MODE (scans will be saved in memory only)."
            )
            self.demo_mode = True
            return

        if not self.sheet_id:
            logger.warning(
                "GOOGLE_SHEET_ID environment variable is not set. "
                "Running in DEMO MODE (scans will be saved in memory only)."
            )
            self.demo_mode = True
            return

        try:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive"
            ]
            creds = Credentials.from_service_account_file(self.credentials_path, scopes=scopes)
            self.client = gspread.authorize(creds)
            self.spreadsheet = self.client.open_by_key(self.sheet_id)
            
            # Get worksheet, or create if it doesn't exist
            try:
                self.sheet = self.spreadsheet.worksheet(self.sheet_name)
            except gspread.exceptions.WorksheetNotFound:
                logger.info(f"Worksheet '{self.sheet_name}' not found. Creating it.")
                self.sheet = self.spreadsheet.add_worksheet(title=self.sheet_name, rows="1000", cols="3")
                # Add headers
                self.sheet.append_row(["Timestamp", "EAN Code", "Device/Source"])
                
            logger.info("Successfully connected to Google Sheets!")
            self.demo_mode = False
        except Exception as e:
            logger.error(f"Failed to connect to Google Sheets: {e}. Falling back to DEMO MODE.")
            self.demo_mode = True

    def append_scan(self, ean: str, device_info: Optional[str] = "Web Browser") -> Dict[str, Any]:
        """Appends a scanned EAN code to the Google Sheet or local memory (if in demo mode)."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        device_info = device_info or "Web Browser"
        
        record = {
            "timestamp": timestamp,
            "ean": ean,
            "device": device_info,
            "mode": "Google Sheets" if not self.demo_mode else "Demo (Local Memory)"
        }
        
        if self.demo_mode:
            # Insert at the beginning of the list to simulate latest first
            self.demo_db.insert(0, record)
            # Limit memory db size
            if len(self.demo_db) > 100:
                self.demo_db.pop()
            logger.info(f"[Demo Mode] Appended: {record}")
            return record
        
        try:
            # Google Sheets append
            self.sheet.append_row([timestamp, ean, device_info])
            logger.info(f"[Google Sheets] Appended: {record}")
            return record
        except Exception as e:
            logger.error(f"Failed to append to Google Sheets: {e}. Storing in memory fallback.")
            # Fallback to local array in case sheet API fails temporarily
            self.demo_db.insert(0, record)
            return {**record, "mode": "Temporary Fallback (Error)"}

    def get_recent_scans(self, limit: int = 15) -> List[Dict[str, Any]]:
        """Retrieves recent scans from Google Sheets or local memory."""
        if self.demo_mode:
            return self.demo_db[:limit]
            
        try:
            # Retrieve values from Google Sheets
            # Format is: [ ["Timestamp", "EAN Code", "Device/Source"], ["2026-07-06...", "12345678", "Web"], ... ]
            all_records = self.sheet.get_all_values()
            
            if len(all_records) <= 1:
                return []
                
            # Exclude header and reverse order to get newest scans first
            headers = all_records[0]
            data_rows = all_records[1:]
            
            scans = []
            for row in reversed(data_rows):
                if len(row) >= 2:
                    scans.append({
                        "timestamp": row[0],
                        "ean": row[1],
                        "device": row[2] if len(row) > 2 else "Unknown",
                        "mode": "Google Sheets"
                    })
                if len(scans) >= limit:
                    break
            return scans
        except Exception as e:
            logger.error(f"Failed to fetch from Google Sheets: {e}.")
            # Return demo db as fallback
            return self.demo_db[:limit]
