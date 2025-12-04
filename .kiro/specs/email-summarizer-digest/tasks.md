# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create directory structure: src/, tests/, digests/, logs/
  - Create requirements.txt with all dependencies
  - Create .gitignore to exclude credentials, tokens, logs, and cache files
  - Create README.md with setup instructions and usage examples
  - Create example digest file in digests/ directory
  - _Requirements: 8.1, 8.2, 8.4_

- [x] 2. Implement logging module





  - Create src/logger.py with setup_logger function
  - Configure dual output: console and file (logs/email_summarizer.log)
  - Set up log formatting with timestamps and severity levels
  - Implement structured logging for operations
  - _Requirements: 7.1, 7.2, 7.3_

- [ ]* 2.1 Write property test for dual logging output
  - **Property 16: Dual logging output**
  - **Validates: Requirements 7.2**

- [ ]* 2.2 Write property test for error stack traces
  - **Property 17: Error logs include stack traces**
  - **Validates: Requirements 7.3**
-

- [x] 3. Implement authentication module




  - Create src/auth.py with OAuth2 authentication functions
  - Implement authenticate() function for OAuth2 flow
  - Implement load_credentials() to load saved tokens
  - Implement save_credentials() to persist tokens to token.json
  - Add error handling for missing/invalid credentials
  - _Requirements: 1.1, 1.2, 1.3, 1.4_

- [ ]* 3.1 Write property test for credential persistence
  - **Property 1: Credential persistence round-trip**
  - **Validates: Requirements 1.4**

- [ ]* 3.2 Write property test for invalid credentials
  - **Property 2: Invalid credentials fail gracefully**
  - **Validates: Requirements 1.2**

- [x] 4. Implement email processor module





  - Create src/email_processor.py with Email dataclass
  - Implement connect_imap() to establish IMAP connection using OAuth2
  - Implement fetch_unread_emails() to retrieve unread emails from INBOX
  - Implement parse_email() to extract sender, subject, timestamp, body
  - Implement html_to_text() for HTML email body conversion
  - Implement mark_as_read() to update email status via IMAP
  - Add retry logic for network errors (max 3 attempts)
  - Add handling for empty inbox
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 5.1, 5.2, 5.3_

- [ ]* 4.1 Write property test for email parsing completeness
  - **Property 3: Email parsing completeness**
  - **Validates: Requirements 2.3**

- [ ]* 4.2 Write property test for HTML to text conversion
  - **Property 4: HTML to text conversion produces output**
  - **Validates: Requirements 2.4**

- [ ]* 4.3 Write property test for retry logic
  - **Property 5: Retry logic on network failures**
  - **Validates: Requirements 2.5**

- [ ]* 4.4 Write property test for mark as read
  - **Property 12: Email marked as read after processing**
  - **Validates: Requirements 5.1**

- [ ]* 4.5 Write property test for error continuation
  - **Property 13: Error handling continues processing**
  - **Validates: Requirements 5.2**

- [x] 5. Implement summarizer module





  - Create src/summarizer.py with EmailSummary dataclass
  - Implement llm_summarize() placeholder function (returns mock summary)
  - Implement fallback_summary() for error cases (first 200 chars)
  - Add error handling and logging for summarization failures
  - _Requirements: 3.1, 3.2, 3.3, 3.4_

- [ ]* 5.1 Write property test for summarization invocation
  - **Property 6: Summarization invocation**
  - **Validates: Requirements 3.1, 3.2**

- [ ]* 5.2 Write property test for fallback summary
  - **Property 7: Summarization fallback on failure**
  - **Validates: Requirements 3.3**

- [ ]* 5.3 Write property test for independent summarization
  - **Property 8: Independent email summarization**
  - **Validates: Requirements 3.4**

- [x] 6. Implement digest generator module





  - Create src/digest_generator.py
  - Implement generate_digest() to create markdown content from email summaries
  - Implement format_email_entry() to format individual emails as markdown
  - Implement save_digest() to write/append to digest files
  - Add logic to create digests/ directory if missing
  - Implement filename generation with YYYY-MM-DD.md format
  - Add append logic for existing digest files
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [ ]* 6.1 Write property test for digest filename format
  - **Property 9: Digest filename format**
  - **Validates: Requirements 4.1, 4.2**

- [ ]* 6.2 Write property test for digest content completeness
  - **Property 10: Digest content completeness**
  - **Validates: Requirements 4.4**

- [ ]* 6.3 Write property test for digest append behavior
  - **Property 11: Digest append behavior**
  - **Validates: Requirements 4.5**

- [x] 7. Implement CLI main module





  - Create src/main.py with argument parsing using argparse
  - Implement main() function to parse --fetch and --digest commands
  - Implement handle_fetch() workflow: authenticate → fetch → summarize → generate digest → mark as read
  - Implement handle_digest() workflow: generate digest from cached emails
  - Add help text for no arguments or invalid commands
  - Add error handling and exit codes
  - Wire all modules together with proper error handling
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [ ]* 7.1 Write property test for invalid CLI commands
  - **Property 14: Invalid CLI commands show help**
  - **Validates: Requirements 6.3**

- [ ]* 7.2 Write property test for operation logging
  - **Property 15: All operations are logged**
  - **Validates: Requirements 7.1**

- [x] 8. Checkpoint - Ensure all tests pass




  - Ensure all tests pass, ask the user if questions arise.

- [ ]* 9. Write integration tests
  - Create tests/test_integration.py
  - Test end-to-end fetch workflow with mocked Gmail API
  - Test end-to-end digest workflow
  - Test error scenarios across module boundaries
  - Verify digest file output format
  - _Requirements: All_
