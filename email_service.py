import logging
from imap_tools import MailBox, AND
from datetime import datetime, timedelta
import traceback
import random
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_conversation_url(email_body):
    """
    Extracts the LeBonCoin conversation URL from an email body.
    Returns the URL if found, None otherwise.
    """
    if not email_body:
        return None
    
    # Patterns for LeBonCoin conversation URLs
    patterns = [
        # Direct conversation link
        r'https?://www\.leboncoin\.fr/lm/conversation/[^\s"<>\'\)]+',
        # Message/reply links
        r'https?://www\.leboncoin\.fr/[^\s"<>\'\)]*message[^\s"<>\'\)]*',
        # Discussion links
        r'https?://www\.leboncoin\.fr/[^\s"<>\'\)]*discussion[^\s"<>\'\)]*',
        # Generic leboncoin reply/answer links
        r'https?://www\.leboncoin\.fr/[^\s"<>\'\)]*repondre[^\s"<>\'\)]*',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, email_body, re.IGNORECASE)
        if match:
            url = match.group(0)
            # Clean up the URL (remove trailing punctuation, tracking params etc.)
            url = url.rstrip('.,;:!?)')
            logger.info(f"Found conversation URL: {url}")
            return url
    
    return None

def get_mock_emails():
    """Generates fake emails for testing purposes."""
    logger.info("Generating MOCK emails for testing...")
    mock_accounts = ["test1@outlook.com", "test2@hotmail.fr"]
    mock_emails = []
    
    for i in range(5):
        account = random.choice(mock_accounts)
        mock_emails.append({
            'id': f'mock_{i}',
            'account_id': f'Compte Test {mock_accounts.index(account)+1}',
            'account_email': account,
            'subject': f"Nouvelle annonce : iPhone {12+i} Pro",
            'from': "ne-pas-repondre@leboncoin.fr",
            'date': (datetime.now() - timedelta(minutes=i*15)).isoformat(),
            'snippet': "Votre recherche a donné de nouveaux résultats...",
            'is_seen': i > 2
        })
    return mock_emails

def fetch_recent_emails(accounts, limit_per_account=20):
    """
    Fetches recent emails from Leboncoin for a list of accounts.
    Supports standard IMAP connection (Gmail or Outlook).
    """
    all_emails = []
    
    for account in accounts:
        email = account.get('Email')
        password = account.get('Mail_Password')
        account_id = account.get('ID', 'Unknown')
        
        if not email or not password:
            logger.warning(f"Skipping account {account_id}: Missing Email or Mail_Password")
            continue
            
        logger.info(f"Fetching emails for {email}...")
        
        try:
            # Determine host based on email domain
            host = 'imap.gmail.com' if 'gmail' in email.lower() else 'outlook.office365.com'
            
            # Add timeout to prevent blocking on Ctrl+C
            with MailBox(host, timeout=30).login(email, password) as mailbox:
                
                # Fetch only Leboncoin emails
                # We interpret "viens de Leboncoin" as containing "leboncoin" in sender
                criteria = AND(from_="leboncoin")
                
                count = 0
                for msg in mailbox.fetch(criteria, limit=limit_per_account, reverse=True):
                    # Categorize based on subject keywords
                    subject_lower = (msg.subject or "").lower()
                    sender_lower = (msg.from_ or "").lower()
                    
                    # Detect category
                    if "messagerie" in sender_lower or "nouveau message" in subject_lower:
                        category = "messages"
                    elif "refus" in subject_lower:
                        category = "refusees"
                    elif "supprim" in subject_lower or "suppression" in subject_lower:
                        category = "supprimees"
                    elif "en ligne" in subject_lower or "validé" in subject_lower:
                        category = "en_ligne"
                    else:
                        category = "autres"
                    
                    # Get full email content for URL extraction
                    full_body = msg.text or msg.html or ""
                    
                    # Extract conversation URL for message notifications
                    conversation_url = None
                    if category == "messages":
                        conversation_url = extract_conversation_url(full_body)
                    
                    email_data = {
                        'id': msg.uid,
                        'account_id': account_id,
                        'account_email': email,
                        'subject': msg.subject,
                        'from': msg.from_,
                        'date': msg.date.isoformat(),
                        'snippet': msg.text[:200] if msg.text else (msg.html[:200] if msg.html else ""),
                        'is_seen': '\\Seen' in msg.flags,
                        'category': category,
                        'conversation_url': conversation_url
                    }
                    all_emails.append(email_data)
                    count += 1
                    
            logger.info(f"Successfully fetched {count} emails for {email}")
            
        except Exception as e:
            logger.error(f"Failed to fetch emails for {email}: {str(e)}")
            continue
            
    all_emails.sort(key=lambda x: x['date'], reverse=True)
    return all_emails

if __name__ == "__main__":
    # Test stub
    pass
