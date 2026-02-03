from __future__ import annotations

from typing import Optional
import pandas as pd

from config import REQUIRED_COLUMNS

# Optional Google Sheets dependencies:
# pip install gspread google-auth
try:
    import gspread
    from google.oauth2.service_account import Credentials
except Exception:  # pragma: no cover
    gspread = None
    Credentials = None


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "Dataset missing required columns: "
            + ", ".join(missing)
            + ". Please align your sheet/excel headers."
        )

    df = df.copy()
    df["Schedule "] = pd.to_datetime(df["Schedule "], errors="coerce")
    return df


def load_from_excel(xlsx_path: str) -> pd.DataFrame:
    df = pd.read_excel(xlsx_path)
    return _normalize_columns(df)


def load_from_google_sheets(
    *,
    sheet_id: str,
    worksheet_name: str,
    service_account_info: dict,
    readonly: bool = True,
) -> pd.DataFrame:
    """
    Secure-by-default loader using a Google Cloud Service Account.

    Recommended:
      - Share ONLY the target spreadsheet with the service account email
      - Use read-only scope when possible
      - Store credentials in Streamlit secrets or environment variables
    """
    if gspread is None or Credentials is None:
        raise ImportError("Missing dependencies for Google Sheets. Install: gspread google-auth")

    scopes = ["https://www.googleapis.com/auth/spreadsheets.readonly"] if readonly else [
        "https://www.googleapis.com/auth/spreadsheets"
    ]
    creds = Credentials.from_service_account_info(service_account_info, scopes=scopes)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(sheet_id)
    ws = sh.worksheet(worksheet_name)

    data = ws.get_all_records()
    df = pd.DataFrame(data)
    return _normalize_columns(df)


def load_data(
    *,
    source: str,
    excel_path: Optional[str] = None,
    sheet_id: Optional[str] = None,
    worksheet_name: Optional[str] = None,
    service_account_info: Optional[dict] = None,
) -> pd.DataFrame:
    """
    source: 'excel' or 'gsheet'
    """
    if source == "excel":
        if not excel_path:
            raise ValueError("excel_path is required for source='excel'")
        return load_from_excel(excel_path)

    if source == "gsheet":
        if not (sheet_id and worksheet_name and service_account_info):
            raise ValueError("sheet_id, worksheet_name, and service_account_info are required for source='gsheet'")
        return load_from_google_sheets(
            sheet_id=sheet_id,
            worksheet_name=worksheet_name,
            service_account_info=service_account_info,
            readonly=True,
        )

    raise ValueError("Invalid source. Use 'excel' or 'gsheet'.")
