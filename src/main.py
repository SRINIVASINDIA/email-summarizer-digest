"""
CLI main module for Email Summarizer Daily Digest.

Provides command-line interface for fetching emails and generating digests.
Orchestrates authentication, email processing, summarization, and digest generation.
"""

import argparse
import sys
from datetime import datetime
from typing import List

from src.auth import authenticate
from src.email_processor import connect_imap, fetch_unread_emails, mark_as_read, Email
from src.summarizer import summarize_email, EmailSummary
from src.digest_generator import generate_digest, save_digest, get_digest_filepath
from src.logger import setup_logger, log_operation


# Set up module logger
logger = setup_logger(__name__)


def handle_fetch() -> int:
    """
    Execute the fetch workflow: authenticate → fetch → summarize → generate digest → mark as read.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        log_operation(logger, "fetch_workflow", "started")
        
        # Step 1: Authenticate
        logger.info("Step 1: Authenticating with Gmail...")
        try:
            credentials = authenticate()
        except Exception as e:
            logger.error(f"Authentication failed: {e}", exc_info=True)
            return 1
        
        # Step 2: Connect to IMAP and fetch emails
        logger.info("Step 2: Connecting to IMAP and fetching unread emails...")
        try:
            imap_client = connect_imap(credentials)
            emails = fetch_unread_emails(imap_client)
        except Exception as e:
            logger.error(f"Failed to fetch emails: {e}", exc_info=True)
            return 1
        
        if not emails:
            logger.info("No unread emails to process")
            log_operation(logger, "fetch_workflow", "completed", emails_processed=0)
            return 0
        
        # Step 3: Summarize emails
        logger.info(f"Step 3: Summarizing {len(emails)} email(s)...")
        email_summaries: List[EmailSummary] = []
        
        for email_obj in emails:
            try:
                summary = summarize_email(
                    sender=email_obj.sender,
                    subject=email_obj.subject,
                    timestamp=email_obj.timestamp,
                    body_text=email_obj.body_text
                )
                email_summaries.append(summary)
            except Exception as e:
                logger.error(
                    f"Failed to summarize email from {email_obj.sender}: {e}",
                    exc_info=True
                )
                # Continue processing other emails
                continue
        
        if not email_summaries:
            logger.warning("No emails were successfully summarized")
            return 1
        
        # Step 4: Generate and save digest
        logger.info("Step 4: Generating digest...")
        try:
            current_date = datetime.now()
            date_str = current_date.strftime("%Y-%m-%d")
            
            digest_content = generate_digest(email_summaries, date_str)
            digest_filepath = get_digest_filepath(current_date)
            
            save_digest(digest_content, digest_filepath)
            logger.info(f"Digest saved to {digest_filepath}")
        except Exception as e:
            logger.error(f"Failed to generate or save digest: {e}", exc_info=True)
            return 1
        
        # Step 5: Mark emails as read
        logger.info("Step 5: Marking emails as read...")
        marked_count = 0
        for email_obj in emails:
            try:
                mark_as_read(imap_client, email_obj.id)
                marked_count += 1
            except Exception as e:
                # Error already logged in mark_as_read, continue with others
                continue
        
        # Close IMAP connection
        try:
            imap_client.close()
            imap_client.logout()
        except Exception as e:
            logger.warning(f"Error closing IMAP connection: {e}")
        
        # Log summary
        logger.info(
            f"Fetch workflow completed successfully: "
            f"{len(email_summaries)} emails processed, "
            f"{marked_count} marked as read"
        )
        log_operation(
            logger,
            "fetch_workflow",
            "completed",
            emails_processed=len(email_summaries),
            emails_marked_read=marked_count
        )
        
        return 0
        
    except Exception as e:
        logger.error(f"Unexpected error in fetch workflow: {e}", exc_info=True)
        log_operation(logger, "fetch_workflow", "failed", error=str(e))
        return 1


def handle_digest() -> int:
    """
    Execute the digest workflow: generate digest from cached emails.
    
    Note: This is a placeholder implementation. In a full implementation,
    this would load previously fetched emails from a cache/database.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        log_operation(logger, "digest_workflow", "started")
        
        logger.info("Digest-only workflow is not yet fully implemented")
        logger.info("This would generate a digest from previously cached emails")
        logger.info("For now, use --fetch to fetch and generate digest in one step")
        
        log_operation(logger, "digest_workflow", "completed")
        return 0
        
    except Exception as e:
        logger.error(f"Unexpected error in digest workflow: {e}", exc_info=True)
        log_operation(logger, "digest_workflow", "failed", error=str(e))
        return 1


def main() -> int:
    """
    Main entry point for the CLI application.
    
    Parses command-line arguments and routes to appropriate handler.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    # Create argument parser
    parser = argparse.ArgumentParser(
        prog="email-summarizer",
        description="Email Summarizer Daily Digest - Fetch and summarize Gmail emails",
        epilog="Example: python -m src.main --fetch"
    )
    
    # Add mutually exclusive command arguments
    command_group = parser.add_mutually_exclusive_group()
    command_group.add_argument(
        "--fetch",
        action="store_true",
        help="Fetch unread emails, summarize them, and generate a daily digest"
    )
    command_group.add_argument(
        "--digest",
        action="store_true",
        help="Generate digest from previously fetched emails (not yet implemented)"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Route to appropriate handler
    if args.fetch:
        logger.info("Starting fetch workflow")
        return handle_fetch()
    elif args.digest:
        logger.info("Starting digest workflow")
        return handle_digest()
    else:
        # No command provided - show help
        parser.print_help()
        logger.info("No command provided - displaying help")
        return 1


if __name__ == "__main__":
    sys.exit(main())
