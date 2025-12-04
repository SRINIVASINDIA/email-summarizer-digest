# Email Summarizer Daily Digest

A Python CLI tool that fetches unread Gmail emails, summarizes them using an LLM, and generates organized daily digest files in markdown format.

## Features

- **OAuth2 Authentication**: Secure Gmail access without storing passwords
- **Automated Email Fetching**: Retrieves all unread emails from your inbox
- **LLM Summarization**: Generates concise summaries of email content
- **Daily Digest Generation**: Creates organized markdown files with all email summaries
- **Comprehensive Logging**: Detailed logs for monitoring and troubleshooting
- **Error Handling**: Graceful handling of network errors, authentication issues, and edge cases

## Prerequisites

- Python 3.8 or higher
- Gmail account
- Google Cloud project with Gmail API enabled
- OAuth2 credentials file (`credentials.json`)

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API for your project
4. Create OAuth2 credentials (Desktop application type)
5. Download the credentials file and save it as `credentials.json` in the project root

### 3. Configure OAuth2 Scopes

The application requires the following Gmail API scopes:
- `https://www.googleapis.com/auth/gmail.readonly` - Read emails
- `https://www.googleapis.com/auth/gmail.modify` - Mark emails as read

### 4. First Run Authentication

On first run, the application will:
1. Open a browser window for OAuth2 authentication
2. Ask you to grant permissions to access your Gmail
3. Save the authentication token to `token.json` for future use

## Usage

### Fetch Emails and Generate Digest

Fetch all unread emails, summarize them, and create a daily digest:

```bash
python src/main.py --fetch
```

This command will:
1. Authenticate with Gmail (or use saved credentials)
2. Fetch all unread emails from your inbox
3. Summarize each email using the LLM
4. Generate a markdown digest file in `digests/YYYY-MM-DD.md`
5. Mark processed emails as read

### Generate Digest from Cached Emails

Generate a digest from previously fetched emails without fetching new ones:

```bash
python src/main.py --digest
```

### Display Help

```bash
python src/main.py
```

or

```bash
python src/main.py --help
```

## Output Format

Digest files are saved in the `digests/` directory with the filename format `YYYY-MM-DD.md`.

Example digest content:

```markdown
# Email Digest - 2025-12-04

## Email from sender@example.com
**Subject:** Important Update
**Time:** 2025-12-04 09:30:15

Summary: This email contains important information about...

---

## Email from another@example.com
**Subject:** Meeting Reminder
**Time:** 2025-12-04 10:15:42

Summary: Reminder about the upcoming meeting scheduled for...

---
```

## Project Structure

```
email-summarizer-digest/
├── src/
│   ├── main.py              # CLI entry point
│   ├── auth.py              # OAuth2 authentication
│   ├── email_processor.py   # Email fetching and parsing
│   ├── summarizer.py        # LLM summarization
│   ├── digest_generator.py  # Digest file generation
│   └── logger.py            # Logging configuration
├── tests/
│   └── (test files)
├── digests/
│   └── (generated digest files)
├── logs/
│   └── (log files)
├── requirements.txt
├── README.md
└── .gitignore
```

## Logging

Logs are written to both:
- Console output (for real-time monitoring)
- Log file at `logs/email_summarizer.log`

Log levels:
- **INFO**: Normal operations (fetching, summarizing, saving)
- **WARNING**: Non-critical issues (skipped emails, fallback summaries)
- **ERROR**: Critical errors with stack traces

## Error Handling

The application handles various error scenarios:

- **Authentication failures**: Prompts for re-authentication
- **Network errors**: Retries up to 3 times with exponential backoff
- **Empty inbox**: Logs informational message and exits gracefully
- **Summarization failures**: Falls back to first 200 characters of email body
- **File system errors**: Creates missing directories automatically

## LLM Integration

The `llm_summarize()` function in `src/summarizer.py` is currently a placeholder. To integrate with an actual LLM:

1. Choose your LLM provider (OpenAI, Anthropic, local model, etc.)
2. Install the appropriate SDK
3. Replace the placeholder implementation with actual API calls
4. Add API key configuration (use environment variables)

Example for OpenAI:

```python
import openai

def llm_summarize(text: str) -> str:
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Summarize the following email concisely."},
            {"role": "user", "content": text}
        ]
    )
    return response.choices[0].message.content
```

## Security Notes

- Never commit `credentials.json` or `token.json` to version control
- Store tokens with appropriate file permissions (600 on Unix systems)
- Use environment variables for sensitive configuration
- The `.gitignore` file is configured to exclude sensitive files

## Testing

Run the test suite:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest --cov=src tests/
```

## Troubleshooting

### Authentication Issues

If you encounter authentication errors:
1. Delete `token.json`
2. Run the application again to re-authenticate
3. Ensure `credentials.json` is valid and in the project root

### No Emails Fetched

- Check that you have unread emails in your inbox
- Verify the IMAP connection is successful (check logs)
- Ensure Gmail API permissions are granted

### Import Errors

Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## License

This project is provided as-is for personal use.

## Contributing

This is a personal automation tool. Feel free to fork and customize for your needs.
