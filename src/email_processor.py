"""
Email processor module for fetching and parsing Gmail emails via IMAP.

Handles IMAP connection, email fetching, parsing, HTML conversion, and status updates.
"""

import imaplib
import email
from email.message import Message
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import time
import base64
from html2text import html2text
from google.oauth2.credentials import Credentials
from src.logger import setup_logger

logger = setup_logger(__name__)


@dataclass
class Email:
    """Represents a parsed email message."""
    id: str
    sender: str
    subject: str
    timestamp: datetime
    body_text: str
    raw_message: bytes


def connect_imap(credentials: Credentials, max_retries: int = 3) -> imaplib.IMAP4_SSL:
    """
    Establish IMAP connection to Gmail using OAuth2 credentials.
    
    Args:
        credentials: OAuth2 credentials for authentication.
        max_retries: Maximum number of connection attempts.
        
    Returns:
        Connected IMAP4_SSL client.
        
    Raises:
        Exception: If connection fails after max retries.
    """
    imap_server = 'imap.gmail.com'
    imap_port = 993
    
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Connecting to IMAP server {imap_server} (attempt {attempt}/{max_retries})")
            
            # Create IMAP connection
            imap_client = imaplib.IMAP4_SSL(imap_server, imap_port)
            
            # Generate OAuth2 authentication string
            auth_string = f"user={credentials.token}\x01auth=Bearer {credentials.token}\x01\x01"
            auth_bytes = auth_string.encode('utf-8')
            
            # Authenticate using OAuth2
            imap_client.authenticate('XOAUTH2', lambda x: auth_bytes)
            
            logger.info("Successfully connected to IMAP server")
            return imap_client
            
        except Exception as e:
            logger.error(f"IMAP connection attempt {attempt} failed: {e}", exc_info=True)
            
            if attempt < max_retries:
                wait_time = 2 ** attempt  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed to connect to IMAP after {max_retries} attempts")
                raise


def fetch_unread_emails(imap_client: imaplib.IMAP4_SSL, max_retries: int = 3) -> List[Email]:
    """
    Retrieve all unread emails from the INBOX folder.
    
    Args:
        imap_client: Connected IMAP client.
        max_retries: Maximum number of retry attempts for network errors.
        
    Returns:
        List of Email objects representing unread emails.
    """
    emails = []
    
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Fetching unread emails (attempt {attempt}/{max_retries})")
            
            # Select INBOX folder
            status, messages = imap_client.select('INBOX')
            if status != 'OK':
                raise Exception(f"Failed to select INBOX: {messages}")
            
            # Search for unread emails
            status, message_ids = imap_client.search(None, 'UNSEEN')
            if status != 'OK':
                raise Exception(f"Failed to search for unread emails: {message_ids}")
            
            # Parse message IDs
            id_list = message_ids[0].split()
            
            if not id_list:
                logger.info("No unread emails found in inbox")
                return []
            
            logger.info(f"Found {len(id_list)} unread email(s)")
            
            # Fetch each email
            for email_id in id_list:
                try:
                    status, msg_data = imap_client.fetch(email_id, '(RFC822)')
                    if status != 'OK':
                        logger.warning(f"Failed to fetch email {email_id}: {msg_data}")
                        continue
                    
                    raw_email = msg_data[0][1]
                    parsed_email = parse_email(email_id.decode('utf-8'), raw_email)
                    emails.append(parsed_email)
                    
                except Exception as e:
                    logger.warning(f"Error parsing email {email_id}: {e}", exc_info=True)
                    continue
            
            logger.info(f"Successfully fetched {len(emails)} email(s)")
            return emails
            
        except Exception as e:
            logger.error(f"Fetch attempt {attempt} failed: {e}", exc_info=True)
            
            if attempt < max_retries:
                wait_time = 2 ** attempt
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"Failed to fetch emails after {max_retries} attempts")
                raise


def parse_email(email_id: str, raw_email: bytes) -> Email:
    """
    Extract structured data from raw email bytes.
    
    Args:
        email_id: Unique identifier for the email.
        raw_email: Raw email message bytes.
        
    Returns:
        Email object with extracted fields.
    """
    msg = email.message_from_bytes(raw_email)
    
    # Extract sender
    sender = msg.get('From', 'Unknown')
    
    # Extract subject
    subject = msg.get('Subject', 'No Subject')
    
    # Extract timestamp
    date_str = msg.get('Date', '')
    try:
        timestamp = email.utils.parsedate_to_datetime(date_str)
    except Exception as e:
        logger.warning(f"Failed to parse date '{date_str}': {e}")
        timestamp = datetime.now()
    
    # Extract body text
    body_text = _extract_body(msg)
    
    logger.debug(f"Parsed email {email_id}: from={sender}, subject={subject}")
    
    return Email(
        id=email_id,
        sender=sender,
        subject=subject,
        timestamp=timestamp,
        body_text=body_text,
        raw_message=raw_email
    )


def _extract_body(msg: Message) -> str:
    """
    Extract body text from email message, handling multipart and HTML content.
    
    Args:
        msg: Email message object.
        
    Returns:
        Plain text body content.
    """
    body_text = ""
    
    if msg.is_multipart():
        # Handle multipart messages
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get('Content-Disposition', ''))
            
            # Skip attachments
            if 'attachment' in content_disposition:
                continue
            
            try:
                payload = part.get_payload(decode=True)
                if payload is None:
                    continue
                
                charset = part.get_content_charset() or 'utf-8'
                text = payload.decode(charset, errors='replace')
                
                if content_type == 'text/plain':
                    body_text = text
                    break  # Prefer plain text
                elif content_type == 'text/html' and not body_text:
                    body_text = html_to_text(text)
                    
            except Exception as e:
                logger.warning(f"Error extracting body part: {e}")
                continue
    else:
        # Handle single-part messages
        try:
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                text = payload.decode(charset, errors='replace')
                
                content_type = msg.get_content_type()
                if content_type == 'text/html':
                    body_text = html_to_text(text)
                else:
                    body_text = text
        except Exception as e:
            logger.warning(f"Error extracting body: {e}")
            body_text = ""
    
    return body_text.strip()


def html_to_text(html: str) -> str:
    """
    Convert HTML email body to plain text while preserving readability.
    
    Args:
        html: HTML content string.
        
    Returns:
        Plain text conversion of HTML.
    """
    try:
        # Use html2text library for conversion
        text = html2text(html)
        return text.strip()
    except Exception as e:
        logger.warning(f"HTML to text conversion failed: {e}")
        # Fallback: strip HTML tags manually
        import re
        text = re.sub('<[^<]+?>', '', html)
        return text.strip()


def mark_as_read(imap_client: imaplib.IMAP4_SSL, email_id: str) -> None:
    """
    Update email status to mark as read via IMAP.
    
    Args:
        imap_client: Connected IMAP client.
        email_id: ID of the email to mark as read.
    """
    try:
        logger.info(f"Marking email {email_id} as read")
        
        # Add \Seen flag to mark as read
        status, response = imap_client.store(email_id.encode('utf-8'), '+FLAGS', '\\Seen')
        
        if status != 'OK':
            raise Exception(f"Failed to mark email as read: {response}")
        
        logger.info(f"Successfully marked email {email_id} as read")
        
    except Exception as e:
        logger.error(f"Error marking email {email_id} as read: {e}", exc_info=True)
        # Don't raise - continue processing other emails
