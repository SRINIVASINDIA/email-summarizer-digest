"""
Authentication module for Gmail OAuth2.

Handles OAuth2 authentication flow, credential loading, and credential persistence.
"""

import os
import json
from typing import Optional
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from src.logger import setup_logger

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

logger = setup_logger(__name__)


def load_credentials() -> Optional[Credentials]:
    """
    Load saved OAuth2 credentials from token.json.
    
    Returns:
        Credentials object if token file exists and is valid, None otherwise.
    """
    token_path = 'token.json'
    
    if not os.path.exists(token_path):
        logger.info("No saved credentials found at token.json")
        return None
    
    try:
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        logger.info("Successfully loaded credentials from token.json")
        return creds
    except Exception as e:
        logger.error(f"Failed to load credentials from token.json: {e}", exc_info=True)
        return None


def save_credentials(creds: Credentials) -> None:
    """
    Persist OAuth2 credentials to token.json.
    
    Args:
        creds: Credentials object to save.
    """
    token_path = 'token.json'
    
    try:
        with open(token_path, 'w') as token_file:
            token_file.write(creds.to_json())
        
        # Set appropriate file permissions (read/write for owner only)
        os.chmod(token_path, 0o600)
        
        logger.info(f"Successfully saved credentials to {token_path}")
    except Exception as e:
        logger.error(f"Failed to save credentials to {token_path}: {e}", exc_info=True)
        raise


def authenticate() -> Credentials:
    """
    Perform OAuth2 authentication flow for Gmail API.
    
    Returns:
        Valid Credentials object.
        
    Raises:
        FileNotFoundError: If credentials.json is missing.
        Exception: If authentication fails.
    """
    creds = None
    
    # Try to load existing credentials
    creds = load_credentials()
    
    # If credentials exist, check if they're valid or need refresh
    if creds:
        if creds.valid:
            logger.info("Existing credentials are valid")
            return creds
        elif creds.expired and creds.refresh_token:
            try:
                logger.info("Refreshing expired credentials")
                creds.refresh(Request())
                save_credentials(creds)
                logger.info("Successfully refreshed credentials")
                return creds
            except Exception as e:
                logger.error(f"Failed to refresh credentials: {e}", exc_info=True)
                creds = None
    
    # If no valid credentials, initiate OAuth2 flow
    credentials_path = 'credentials.json'
    
    if not os.path.exists(credentials_path):
        logger.error(f"Authentication failed: {credentials_path} not found")
        raise FileNotFoundError(
            f"Missing {credentials_path}. Please download OAuth2 credentials from Google Cloud Console."
        )
    
    try:
        logger.info("Initiating OAuth2 authentication flow")
        flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
        creds = flow.run_local_server(port=0)
        save_credentials(creds)
        logger.info("Authentication successful")
        return creds
    except Exception as e:
        logger.error(f"Authentication failed: {e}", exc_info=True)
        raise
