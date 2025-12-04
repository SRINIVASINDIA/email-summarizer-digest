"""
Digest generator module for Email Summarizer Daily Digest.

Creates and manages markdown digest files from email summaries.
Handles file creation, formatting, and append logic.
"""

from pathlib import Path
from datetime import datetime
from typing import List
from src.summarizer import EmailSummary
from src.logger import setup_logger, log_operation


# Set up module logger
logger = setup_logger(__name__)


def format_email_entry(email: EmailSummary) -> str:
    """
    Format a single email summary as markdown.
    
    Creates a markdown section with sender, subject, timestamp, and summary.
    
    Args:
        email: EmailSummary object to format
    
    Returns:
        Formatted markdown string for the email entry
    """
    # Format timestamp as readable string
    time_str = email.timestamp.strftime("%Y-%m-%d %H:%M:%S")
    
    # Create markdown entry
    entry = f"""## Email from {email.sender}
**Subject:** {email.subject}
**Time:** {time_str}

Summary: {email.summary}

---
"""
    
    return entry


def generate_digest(emails: List[EmailSummary], date: str) -> str:
    """
    Create markdown content from a list of email summaries.
    
    Generates a complete digest document with header and formatted email entries.
    
    Args:
        emails: List of EmailSummary objects to include in digest
        date: Date string in YYYY-MM-DD format for the digest header
    
    Returns:
        Complete markdown content for the digest
    """
    logger.info(f"Generating digest for {len(emails)} email(s) on {date}")
    
    # Create digest header
    content = f"# Email Digest - {date}\n\n"
    
    # Add each email entry
    for email in emails:
        entry = format_email_entry(email)
        content += entry + "\n"
    
    log_operation(logger, "digest_generation", "completed", 
                  email_count=len(emails), date=date)
    
    return content


def save_digest(content: str, filepath: Path) -> None:
    """
    Write or append digest content to a file.
    
    Creates the parent directory if it doesn't exist.
    Appends to existing files, creates new files otherwise.
    
    Args:
        filepath: Path object for the digest file location
    """
    try:
        # Create parent directory if it doesn't exist
        filepath.parent.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Ensured directory exists: {filepath.parent}")
        
        # Check if file already exists
        file_exists = filepath.exists()
        
        if file_exists:
            logger.info(f"Appending to existing digest file: {filepath}")
            mode = 'a'
        else:
            logger.info(f"Creating new digest file: {filepath}")
            mode = 'w'
        
        # Write or append content
        with open(filepath, mode, encoding='utf-8') as f:
            f.write(content)
        
        log_operation(logger, "digest_save", "completed", 
                      filepath=str(filepath), mode=mode)
        
        logger.info(f"Successfully saved digest to {filepath}")
        
    except Exception as e:
        logger.error(f"Failed to save digest to {filepath}: {e}", exc_info=True)
        raise


def get_digest_filepath(date: datetime, base_dir: str = "digests") -> Path:
    """
    Generate the filepath for a digest file based on date.
    
    Creates filename in YYYY-MM-DD.md format within the specified directory.
    
    Args:
        date: datetime object for the digest date
        base_dir: Base directory for digest files (default: "digests")
    
    Returns:
        Path object for the digest file
    """
    # Format date as YYYY-MM-DD
    date_str = date.strftime("%Y-%m-%d")
    filename = f"{date_str}.md"
    
    # Create full path
    filepath = Path(base_dir) / filename
    
    logger.debug(f"Generated digest filepath: {filepath}")
    
    return filepath
