# Design Document

## Overview

The Email Summarizer Daily Digest is a Python CLI application that automates the process of fetching unread Gmail emails, summarizing them using an LLM interface, and generating organized daily digest files. The system uses OAuth2 for secure authentication, IMAP for email retrieval, and provides a modular architecture separating concerns for authentication, email processing, summarization, and digest generation.

## Architecture

The system follows a modular architecture with clear separation of concerns:

```
┌─────────────────┐
│   CLI Layer     │  (main.py - argument parsing, command routing)
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼────┐ ┌─▼──────────┐
│ Auth   │ │ Email      │
│ Module │ │ Processor  │
└───┬────┘ └─┬──────────┘
    │        │
    │    ┌───▼────────┐
    │    │ Summarizer │
    │    └───┬────────┘
    │        │
    └────┬───┴─────┐
         │         │
    ┌────▼─────┐ ┌▼────────┐
    │ Digest   │ │ Logger  │
    │ Generator│ │         │
    └──────────┘ └─────────┘
```

### Component Responsibilities

- **CLI Layer**: Parses command-line arguments and orchestrates workflow
- **Auth Module**: Handles OAuth2 authentication and credential management
- **Email Processor**: Connects via IMAP, fetches emails, extracts data
- **Summarizer**: Provides LLM interface for text summarization
- **Digest Generator**: Creates and formats markdown digest files
- **Logger**: Centralized logging to console and file

## Components and Interfaces

### 1. Authentication Module (`auth.py`)

**Purpose**: Manage OAuth2 authentication with Gmail API

**Key Functions**:
- `authenticate() -> Credentials`: Performs OAuth2 flow, returns credentials object
- `load_credentials() -> Optional[Credentials]`: Loads saved credentials from file
- `save_credentials(creds: Credentials) -> None`: Persists credentials to disk

**Dependencies**: `google-auth`, `google-auth-oauthlib`, `google-auth-httplib2`

### 2. Email Processor Module (`email_processor.py`)

**Purpose**: Fetch and parse emails via IMAP

**Key Functions**:
- `connect_imap(credentials: Credentials) -> IMAPClient`: Establishes IMAP connection
- `fetch_unread_emails(imap_client: IMAPClient) -> List[Email]`: Retrieves unread emails
- `parse_email(raw_email: bytes) -> Email`: Extracts structured data from raw email
- `mark_as_read(imap_client: IMAPClient, email_id: str) -> None`: Updates email status
- `html_to_text(html: str) -> str`: Converts HTML email bodies to plain text

**Dependencies**: `imaplib`, `email` (stdlib), `html2text`

### 3. Summarizer Module (`summarizer.py`)

**Purpose**: Provide LLM summarization interface

**Key Functions**:
- `llm_summarize(text: str) -> str`: Placeholder function that returns summary
- `fallback_summary(text: str, max_length: int = 200) -> str`: Creates truncated summary when LLM fails

**Note**: The `llm_summarize` function is a placeholder that can be replaced with actual LLM API calls (OpenAI, Anthropic, etc.)

### 4. Digest Generator Module (`digest_generator.py`)

**Purpose**: Create formatted markdown digest files

**Key Functions**:
- `generate_digest(emails: List[EmailSummary], date: str) -> str`: Creates markdown content
- `save_digest(content: str, filepath: Path) -> None`: Writes digest to file
- `format_email_entry(email: EmailSummary) -> str`: Formats single email as markdown

### 5. Logger Module (`logger.py`)

**Purpose**: Centralized logging configuration

**Key Functions**:
- `setup_logger(name: str) -> logging.Logger`: Configures logger with file and console handlers
- `log_operation(logger: Logger, operation: str, status: str) -> None`: Structured operation logging

### 6. Main CLI (`main.py`)

**Purpose**: Entry point and command orchestration

**Key Functions**:
- `main()`: Parses arguments and routes to appropriate handler
- `handle_fetch()`: Executes fetch workflow
- `handle_digest()`: Executes digest-only workflow

## Data Models

### Email
```python
@dataclass
class Email:
    id: str
    sender: str
    subject: str
    timestamp: datetime
    body_text: str
    raw_message: bytes
```

### EmailSummary
```python
@dataclass
class EmailSummary:
    sender: str
    subject: str
    timestamp: datetime
    summary: str
```

### Credentials
- Uses `google.oauth2.credentials.Credentials` from google-auth library

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Credential persistence round-trip
*For any* valid OAuth2 credentials, saving them to disk and then loading them back should produce equivalent credentials that successfully authenticate
**Validates: Requirements 1.4**

### Property 2: Invalid credentials fail gracefully
*For any* invalid or missing credentials, the authentication process should log an error message and terminate without crashing
**Validates: Requirements 1.2**

### Property 3: Email parsing completeness
*For any* fetched email, the parsed Email object should contain non-empty values for sender, subject, timestamp, and body_text fields
**Validates: Requirements 2.3**

### Property 4: HTML to text conversion produces output
*For any* HTML email body content, the html_to_text conversion should produce a non-empty plain text string
**Validates: Requirements 2.4**

### Property 5: Retry logic on network failures
*For any* network error during email fetch, the system should attempt the operation up to three times before failing
**Validates: Requirements 2.5**

### Property 6: Summarization invocation
*For any* email body text, processing the email should invoke llm_summarize and receive a string summary in return
**Validates: Requirements 3.1, 3.2**

### Property 7: Summarization fallback on failure
*For any* email where summarization fails, the system should log the error and use the first 200 characters of the body as the summary
**Validates: Requirements 3.3**

### Property 8: Independent email summarization
*For any* list of emails, summarizing them should produce one unique summary per email, with no cross-contamination
**Validates: Requirements 3.4**

### Property 9: Digest filename format
*For any* date, the generated digest filename should match the pattern YYYY-MM-DD.md and be located in the digests directory
**Validates: Requirements 4.1, 4.2**

### Property 10: Digest content completeness
*For any* email summary in the digest, the markdown content should include the sender, subject, timestamp, and summary text
**Validates: Requirements 4.4**

### Property 11: Digest append behavior
*For any* existing digest file, generating a new digest for the same date should append new entries rather than overwrite existing content
**Validates: Requirements 4.5**

### Property 12: Email marked as read after processing
*For any* email that is successfully summarized and added to the digest, the email's read status in Gmail should change from unread to read
**Validates: Requirements 5.1**

### Property 13: Error handling continues processing
*For any* email that fails to be marked as read, the system should log the error and continue processing remaining emails
**Validates: Requirements 5.2**

### Property 14: Invalid CLI commands show help
*For any* invalid command-line argument, the system should display usage instructions and exit with a non-zero status code
**Validates: Requirements 6.3**

### Property 15: All operations are logged
*For any* system operation (fetch, parse, summarize, save), there should be a corresponding log entry with timestamp and severity level
**Validates: Requirements 7.1**

### Property 16: Dual logging output
*For any* log message, it should appear in both console output and the log file
**Validates: Requirements 7.2**

### Property 17: Error logs include stack traces
*For any* exception or error, the log entry should include the full stack trace information
**Validates: Requirements 7.3**

## Error Handling

### Authentication Errors
- Invalid or expired OAuth2 tokens: Log error, prompt for re-authentication
- Missing credentials file: Initiate OAuth2 flow
- Network errors during auth: Retry with exponential backoff, max 3 attempts

### Email Fetching Errors
- IMAP connection failures: Log error, retry up to 3 times
- Empty inbox: Log informational message, exit gracefully
- Malformed email data: Log warning, skip email, continue processing
- HTML parsing errors: Fall back to raw text extraction

### Summarization Errors
- LLM API failures: Use fallback summary (first 200 chars)
- Empty email body: Use subject line as summary
- Timeout errors: Log error, use fallback

### File System Errors
- Missing digests directory: Create automatically
- Permission errors: Log error with details, exit with error code
- Disk full: Log error, exit gracefully

### General Error Handling Principles
- All errors logged with full context
- Graceful degradation where possible
- Clear error messages for user action
- No silent failures

## Testing Strategy

### Unit Testing Framework
- Use `pytest` as the primary testing framework
- Use `pytest-mock` for mocking external dependencies (Gmail API, IMAP, file system)
- Use `freezegun` for time-based testing (digest filenames)
- Organize tests in `tests/` directory mirroring source structure

### Property-Based Testing Framework
- Use `hypothesis` for property-based testing in Python
- Configure each property test to run minimum 100 iterations
- Tag each property test with comment referencing design document property
- Format: `# Feature: email-summarizer-digest, Property X: <property_text>`

### Unit Test Coverage
- Authentication module: Test OAuth2 flow, credential save/load, error cases
- Email processor: Test IMAP connection, email parsing, HTML conversion, mark as read
- Summarizer: Test llm_summarize placeholder, fallback logic
- Digest generator: Test markdown formatting, file creation, append behavior
- CLI: Test argument parsing, command routing, help text
- Logger: Test log output to console and file

### Property-Based Test Coverage
Each correctness property from the design document will be implemented as a property-based test:
- Property 1: Credential round-trip (save/load cycle)
- Property 2: Invalid credentials handling
- Property 3: Email parsing completeness
- Property 4: HTML to text conversion
- Property 5: Retry logic
- Property 6: Summarization invocation
- Property 7: Fallback summary
- Property 8: Independent summarization
- Property 9: Digest filename format
- Property 10: Digest content completeness
- Property 11: Digest append behavior
- Property 12: Mark as read
- Property 13: Error continuation
- Property 14: Invalid CLI handling
- Property 15: Operation logging
- Property 16: Dual logging
- Property 17: Error stack traces

### Integration Testing
- End-to-end test: Authenticate → Fetch → Summarize → Generate digest → Mark as read
- Test with mock Gmail API responses
- Verify digest file output format and content

### Edge Cases
- Empty inbox (no unread emails)
- No command arguments provided
- Missing digests directory
- HTML emails with complex formatting
- Emails with non-ASCII characters
- Very large email bodies

## Implementation Notes

### OAuth2 Setup
- Requires Google Cloud project with Gmail API enabled
- Credentials file (credentials.json) needed for OAuth2 flow
- Token stored in token.json after first authentication
- Scopes required: `https://www.googleapis.com/auth/gmail.readonly` and `https://www.googleapis.com/auth/gmail.modify`

### IMAP Connection
- Use `imaplib` from Python standard library
- Connect to `imap.gmail.com` on port 993 (SSL)
- Use OAuth2 string for authentication
- Select INBOX folder for operations

### LLM Integration
- `llm_summarize()` is a placeholder function
- Can be replaced with OpenAI API, Anthropic Claude, or local models
- Should accept text string, return summary string
- Implement timeout and error handling in actual implementation

### File Structure
```
email-summarizer-digest/
├── .kiro/
│   └── specs/
│       └── email-summarizer-digest/
│           ├── requirements.md
│           ├── design.md
│           └── tasks.md
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── email_processor.py
│   ├── summarizer.py
│   ├── digest_generator.py
│   └── logger.py
├── tests/
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_email_processor.py
│   ├── test_summarizer.py
│   ├── test_digest_generator.py
│   └── test_integration.py
├── digests/
│   └── (generated digest files)
├── logs/
│   └── (log files)
├── requirements.txt
├── README.md
└── .gitignore
```

### Dependencies
- `google-auth>=2.0.0`
- `google-auth-oauthlib>=1.0.0`
- `google-auth-httplib2>=0.1.0`
- `google-api-python-client>=2.0.0`
- `html2text>=2020.1.16`
- `pytest>=7.0.0`
- `pytest-mock>=3.10.0`
- `hypothesis>=6.0.0`
- `freezegun>=1.2.0`

### Security Considerations
- Never commit credentials.json or token.json to version control
- Store tokens with appropriate file permissions (600)
- Use environment variables for sensitive configuration
- Implement token refresh logic for expired credentials
- Log sanitization to avoid logging sensitive email content
