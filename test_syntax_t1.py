
try:
    from gsheet_manager import get_accounts
    from email_service import fetch_recent_emails
    print("Imports successful.")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
