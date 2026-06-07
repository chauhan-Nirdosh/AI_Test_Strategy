# Layer 1: Architecture - JIRA → GROQ Test Strategy Pipeline

## System Overview

```
┌─────────────┐      ┌─────────────┐      ┌──────────────┐
│  React UI   │─────→│ Python Back │─────→│ GROQ + JIRA  │
│  (Frontend) │      │  end (Tools)│      │  (APIs)      │
└─────────────┘      └─────────────┘      └──────────────┘
    Input:               Processing:         External:
  - Credentials      - Fetch JIRA        - JIRA API
  - JIRA ID          - Call GROQ         - GROQ API
                     - Generate Doc
```

## Component Responsibilities

### Component 1: React Frontend (`react-app/`)
**Goal:** Collect credentials, display results, allow downloads

**Inputs:**
- JIRA Email ID
- JIRA Token (API token)
- JIRA Base URL
- GROQ API Key
- JIRA Issue ID (e.g., VWO-048)

**Processing:**
- Validate input format
- Call backend API endpoint
- Display status/loading state
- Show generated strategy
- Provide download option

**Outputs:**
- JSON strategy document
- Download as .txt or .pdf
- Error messages if failed

**Key Files:**
- `App.jsx` - Main app component
- `components/JiraConfig.jsx` - Input form
- `components/StrategyDisplay.jsx` - Results view
- `utils/api.js` - Backend API calls

---

### Component 2: Python Backend Tools (`tools/`)

#### Tool 2.1: `jira_handshake.py`
**Purpose:** Phase 2 - Verify JIRA connectivity

**Responsibilities:**
- Verify JIRA credentials (Basic Auth)
- Test API endpoint availability
- Extract user info to confirm valid token
- Log results for debugging

**Functions:**
- `verify_jira_connection(email, token, url)` → {success, message, user}
- `fetch_jira_issue(email, token, url, issue_key)` → {success, data}

**Error Handling:**
- Invalid credentials → HTTP 401
- Issue not found → HTTP 404
- Network timeout → Connection error
- Invalid URL format → ValueError

---

#### Tool 2.2: `groq_handshake.py`
**Purpose:** Phase 2 - Verify GROQ connectivity

**Responsibilities:**
- Verify GROQ API credentials (Bearer token)
- Test model availability (openai/gpt-oss-120b)
- Confirm FREE tier works
- Build test prompts

**Functions:**
- `verify_groq_connection(api_key)` → {success, model, response}
- `generate_test_strategy_prompt(jira_data)` → prompt_string
- `generate_test_strategy(api_key, jira_data)` → {success, strategy, tokens_used}

**Error Handling:**
- Invalid API key → HTTP 401
- Rate limit exceeded → HTTP 429
- Model not available → HTTP 400
- Timeout → ConnectionError

---

#### Tool 2.3: `test_strategy_generator.py`
**Purpose:** Phase 3 - Main orchestration (Layer 3)

**Responsibilities:**
- Orchestrate full pipeline: JIRA → GROQ → Document
- Handle all error cases gracefully
- Save intermediate states to `.tmp/`
- Return structured output

**Class: `TestStrategyGenerator`**

Methods:
- `fetch_jira_issue(issue_key)` - Fetch JIRA data
- `generate_strategy_via_groq(jira_data)` - Call GROQ API
- `create_final_document(jira_data, strategy_text)` - Merge data
- `generate_full_strategy(issue_key)` - **Main orchestrator**

**Data Flow:**
```
generate_full_strategy(issue_key)
    ↓
fetch_jira_issue(issue_key)
    ├→ Basic Auth header with email:token
    ├→ GET {JIRA_URL}/rest/api/3/issues/{issue_key}
    └→ Extract: summary, description, status, assignee, priority
    ↓
generate_strategy_via_groq(jira_data)
    ├→ Build system prompt (QA expert role)
    ├→ Build user prompt (JIRA data context)
    ├→ POST to https://api.groq.com/openai/v1/chat/completions
    ├→ Model: openai/gpt-oss-120b (FREE)
    └→ Return: markdown strategy text
    ↓
create_final_document(jira_data, strategy_text)
    ├→ Combine JIRA data + GROQ output
    ├→ Add metadata (generator, timestamp, version)
    ├→ Save to .tmp/ for audit trail
    └→ Return: Structured JSON document
```

---

## API Specifications

### JIRA API (Phase 2 Verification)
**Endpoint:** `{JIRA_URL}/rest/api/3/issues/{issue_key}`

**Authentication:** Basic Auth
```
Header: Authorization: Basic {base64(email:token)}
```

**Response (200 OK):**
```json
{
  "key": "VWO-048",
  "fields": {
    "summary": "User Authentication Testing",
    "description": "Test authentication workflows...",
    "status": {"name": "In Progress"},
    "assignee": {"displayName": "John Doe", "emailAddress": "john@example.com"},
    "priority": {"name": "High"}
  }
}
```

**Error Responses:**
- 401 Unauthorized: Invalid email or token
- 404 Not Found: Issue key doesn't exist
- 429 Too Many Requests: Rate limited

---

### GROQ API (Phase 2 Verification)
**Endpoint:** `https://api.groq.com/openai/v1/chat/completions`

**Authentication:** Bearer Token
```
Header: Authorization: Bearer {API_KEY}
```

**Request:**
```json
{
  "model": "openai/gpt-oss-120b",
  "messages": [
    {"role": "system", "content": "You are a QA expert..."},
    {"role": "user", "content": "Generate test strategy for..."}
  ],
  "max_tokens": 2500,
  "temperature": 0.7
}
```

**Response (200 OK):**
```json
{
  "choices": [
    {
      "message": {
        "content": "# Test Strategy - VWO-048\n\n## Overview\n..."
      }
    }
  ],
  "usage": {
    "total_tokens": 1524,
    "completion_tokens": 1200
  }
}
```

**Error Responses:**
- 401 Unauthorized: Invalid API key
- 429 Too Many Requests: Rate limit (FREE tier limit)
- 400 Bad Request: Invalid model or parameters

---

## File Structure & Temporary Files

### `.tmp/` Contents (Ephemeral - Can be deleted)
```
.tmp/
├── jira_response_VWO-048.json          # Raw JIRA API response
├── groq_response_VWO-048.json          # Raw GROQ API response
└── test_strategy_VWO-048.json          # Final merged document
```

Each file includes:
- Timestamp
- Status code
- Full response data (for audit trail)
- Any errors encountered

---

## Error Handling Rules

### JIRA Connection Errors
1. Invalid credentials (401) → Show: "JIRA email or token is incorrect"
2. Invalid URL → Show: "JIRA URL format is incorrect (use https://domain.atlassian.net)"
3. Issue not found (404) → Show: "Issue VWO-048 doesn't exist in JIRA"
4. Network timeout → Show: "Cannot reach JIRA server (check URL/network)"

### GROQ Connection Errors
1. Invalid API key (401) → Show: "GROQ API key is invalid"
2. Rate limit (429) → Show: "GROQ API rate limit exceeded. Please try again later."
3. Model unavailable (400) → Show: "GROQ model openai/gpt-oss-120b not available"
4. Network timeout → Show: "Cannot reach GROQ servers (check internet)"

### Data Validation
- JIRA issue key must match pattern: `^[A-Z]+-\d+$` (e.g., VWO-048)
- JIRA email must be valid email format
- JIRA token must be non-empty string
- GROQ key must be non-empty string
- All URLs must start with http:// or https://

---

## Safety & Security

### DO NOT:
- Log credentials to console
- Store credentials in plain text files (use .env only)
- Expose API responses with full headers
- Retry failed requests infinitely
- Trust unvalidated user input

### DO:
- Sanitize all URLs (trim trailing slashes)
- Validate input formats before API calls
- Log API responses to `.tmp/` for audit trail
- Timeout all HTTP requests (10-30 seconds max)
- Return user-friendly error messages

---

## Success Criteria (Phase 2 Handshake)

✅ JIRA Connection:
- [ ] Can authenticate with email:token
- [ ] Can fetch test issue (VWO-048)
- [ ] Returns valid JSON response

✅ GROQ Connection:
- [ ] Can authenticate with API key
- [ ] Can call openai/gpt-oss-120b model
- [ ] Returns valid strategy text

✅ End-to-End:
- [ ] Fetch VWO-048 from JIRA
- [ ] Generate strategy via GROQ
- [ ] Return merged document with both data sources
