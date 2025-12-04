"""
Summarizer module for Email Summarizer Daily Digest.

Provides LLM summarization interface with fallback mechanisms.
Implements placeholder LLM function and error handling for summarization failures.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from src.logger import setup_logger, log_operation


# Set up module logger
logger = setup_logger(__name__)


@dataclass
class EmailSummary:
    """
    Data class representing a summarized email.
    
    Attributes:
        sender: Email address of the sender
        subject: Subject line of the email
        timestamp: When the email was received
        summary: Summarized content of the email
    """
    sender: str
    subject: str
    timestamp: datetime
    summary: str


def llm_summarize(text: str) -> str:
    """
    Placeholder function for LLM-based email summarization.
    
    This is a mock implementation that returns a simple summary.
    In production, this would call an actual LLM API (OpenAI, Anthropic, etc.).
    
    Args:
        text: The email body text to summarize
    
    Returns:
        A concise summary string
    
    Raises:
        ValueError: If text is empty or None
    """
    if not text or not text.strip():
        raise ValueError("Cannot summarize empty text")
    
    logger.debug(f"LLM summarization requested for text of length {len(text)}")
    
    # Mock summary - in production, this would call an LLM API
    summary = f"[Mock Summary] This email contains {len(text)} characters of content."
    
    logger.debug(f"LLM summarization completed, summary length: {len(summary)}")
    
    return summary


def fallback_summary(text: str, max_length: int = 200) -> str:
    """
    Create a fallback summary by truncating the text.
    
    Used when LLM summarization fails or is unavailable.
    Returns the first max_length characters of the text.
    
    Args:
        text: The email body text to summarize
        max_length: Maximum length of the fallback summary (default: 200)
    
    Returns:
        Truncated text as fallback summary
    """
    if not text:
        return "[Empty email body]"
    
    # Clean up whitespace
    cleaned_text = " ".join(text.split())
    
    # Truncate to max_length
    if len(cleaned_text) <= max_length:
        return cleaned_text
    
    # Truncate and add ellipsis
    truncated = cleaned_text[:max_length].rsplit(' ', 1)[0]
    return f"{truncated}..."


def summarize_email(sender: str, subject: str, timestamp: datetime, body_text: str) -> EmailSummary:
    """
    Summarize an email using LLM with fallback on failure.
    
    Attempts to use llm_summarize() first, falls back to fallback_summary()
    if LLM summarization fails. Logs all operations and errors.
    
    Args:
        sender: Email address of the sender
        subject: Subject line of the email
        timestamp: When the email was received
        body_text: The email body text to summarize
    
    Returns:
        EmailSummary object with the summarized content
    """
    log_operation(logger, "email_summarization", "started", sender=sender, subject=subject)
    
    summary_text: Optional[str] = None
    
    try:
        # Attempt LLM summarization
        summary_text = llm_summarize(body_text)
        log_operation(logger, "llm_summarization", "completed", summary_length=len(summary_text))
        
    except Exception as e:
        # Log the error with full stack trace
        logger.error(
            f"LLM summarization failed for email from {sender}: {str(e)}",
            exc_info=True
        )
        log_operation(logger, "llm_summarization", "failed", error=str(e))
        
        # Use fallback summary
        summary_text = fallback_summary(body_text)
        log_operation(logger, "fallback_summarization", "completed", summary_length=len(summary_text))
    
    # Create and return EmailSummary object
    email_summary = EmailSummary(
        sender=sender,
        subject=subject,
        timestamp=timestamp,
        summary=summary_text
    )
    
    log_operation(logger, "email_summarization", "completed", sender=sender)
    
    return email_summary
