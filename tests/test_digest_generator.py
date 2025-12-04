"""
Unit tests for digest generator module.
"""

import pytest
from pathlib import Path
from datetime import datetime
from src.digest_generator import (
    format_email_entry,
    generate_digest,
    save_digest,
    get_digest_filepath
)
from src.summarizer import EmailSummary


def test_format_email_entry():
    """Test formatting a single email as markdown."""
    email = EmailSummary(
        sender="test@example.com",
        subject="Test Subject",
        timestamp=datetime(2025, 12, 4, 10, 30, 15),
        summary="This is a test summary."
    )
    
    result = format_email_entry(email)
    
    assert "## Email from test@example.com" in result
    assert "**Subject:** Test Subject" in result
    assert "**Time:** 2025-12-04 10:30:15" in result
    assert "Summary: This is a test summary." in result
    assert "---" in result


def test_generate_digest():
    """Test generating complete digest content."""
    emails = [
        EmailSummary(
            sender="user1@example.com",
            subject="First Email",
            timestamp=datetime(2025, 12, 4, 9, 0, 0),
            summary="First summary."
        ),
        EmailSummary(
            sender="user2@example.com",
            subject="Second Email",
            timestamp=datetime(2025, 12, 4, 10, 0, 0),
            summary="Second summary."
        )
    ]
    
    result = generate_digest(emails, "2025-12-04")
    
    assert "# Email Digest - 2025-12-04" in result
    assert "user1@example.com" in result
    assert "user2@example.com" in result
    assert "First Email" in result
    assert "Second Email" in result


def test_generate_digest_empty_list():
    """Test generating digest with no emails."""
    result = generate_digest([], "2025-12-04")
    
    assert "# Email Digest - 2025-12-04" in result


def test_get_digest_filepath():
    """Test digest filepath generation."""
    date = datetime(2025, 12, 4, 10, 30, 15)
    
    filepath = get_digest_filepath(date)
    
    assert filepath == Path("digests/2025-12-04.md")


def test_get_digest_filepath_custom_dir():
    """Test digest filepath generation with custom directory."""
    date = datetime(2025, 12, 4, 10, 30, 15)
    
    filepath = get_digest_filepath(date, base_dir="custom_dir")
    
    assert filepath == Path("custom_dir/2025-12-04.md")


def test_save_digest_new_file(tmp_path):
    """Test saving digest to a new file."""
    content = "# Test Digest\n\nTest content"
    filepath = tmp_path / "test.md"
    
    save_digest(content, filepath)
    
    assert filepath.exists()
    assert filepath.read_text(encoding='utf-8') == content


def test_save_digest_append(tmp_path):
    """Test appending to existing digest file."""
    filepath = tmp_path / "test.md"
    
    # Create initial file
    initial_content = "# Initial Content\n"
    filepath.write_text(initial_content, encoding='utf-8')
    
    # Append new content
    new_content = "# New Content\n"
    save_digest(new_content, filepath)
    
    # Verify both contents are present
    final_content = filepath.read_text(encoding='utf-8')
    assert initial_content in final_content
    assert new_content in final_content


def test_save_digest_creates_directory(tmp_path):
    """Test that save_digest creates parent directory if missing."""
    filepath = tmp_path / "subdir" / "nested" / "test.md"
    content = "# Test Content\n"
    
    save_digest(content, filepath)
    
    assert filepath.exists()
    assert filepath.read_text(encoding='utf-8') == content
