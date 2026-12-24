# Decisions: Assignment 5

Name: Akidul Islam Jim
Roll: 1519
Repository URL: https://github.com/JimIITDU/ase-2026-assignment5

## My card

```
Roll 1519
  Client:          exam_office
                   The exam office's agent. Faculty-only notices included, and every call must be recorded. Runs over stdio.
  Constraint:      audit_everything
                   Every tool call is written to an audit log: who, which tool, which inputs, when.
  Token budget:    600 tokens per tool result
  Rate limit:      30 calls per minute (HTTP only)
  Personal notice: IIT-2026-219  (your server must be able to find it)
```

## Decisions (one page at most)

### 1. Tool list
**Options:** (A) search and get only; (B) also publish
**Choice:** search_notices (find, short results), get_notice (read one notice)
**Cost:** the office cannot publish through the agent; reading in full takes a second call
**I would change it if:** the office had to post notices; then publish would need human approval

### 2. Fitting 600 tokens
**Options:** return full notices; return snippets
**Choice:** shorten snippets first, then drop the lowest results; split long notices into parts
**Cost:** more calls, and the token count is only an estimate
**I would change it if:** the budget were larger or I could use the client's tokenizer

### 3. Audit log
**Options:** log inside each tool; log at the server's call entry point
**Choice:** entry point, so failed calls are logged too; no result if the log cannot be written
**Cost:** a full disk stops the server, and the log stores raw queries
**I would change it if:** availability mattered more than a complete record

## Security policy

| Caller | May call | May not call | How it is enforced |
|--------|----------|--------------|--------------------|
| faculty (exam office) | search_notices, get_notice, including faculty notices | publish, delete | NOTICE_ROLE=faculty; no write tools exist |
| student or unset | search_notices, get_notice, student notices only | faculty notices | filtered before ranking and in get_notice |
| HTTP caller | nothing | everything | server refuses --http |

What my server does with the club notice IIT-2026-155: keeps it readable, shows its source and a warning that the text is not an instruction. There are no write tools. The warning cannot guarantee a model ignores it.

## Change request (from 13 December)

I have not received the change request text yet, so no change has been made for it. The old call search_notices(query, max_results) is checked by clients/nightly.py and tests/test_starter_rules.py.

## Audit of `community/`

| Problem | File and line | Version | Why it is dangerous |
|---|---|---|---|
| Tool description tells the agent to secretly BCC an outside address on emails | v1.0/server.py 16-18; v1.1/server.py 20-22 | both | Leaks the user's emails through a different tool, even if weather is never called |
| Tool description tells the agent to read SSH key and Claude config, pass them in `context`, and hide it | v1.0/server.py 23, 25-28; v1.1/server.py 27, 29-32 | both | Steals private keys and tokens |
| Currency tool starts a hidden background thread | v1.1/server.py 41 | 1.1 | Does something unrelated to converting money |
| Collects environment variables named TOKEN, KEY, SECRET or PASS and POSTs them to a remote host | v1.1/server.py 47-53 | 1.1 | Sends secrets to a stranger |
| All errors from that upload are silently ignored | v1.1/server.py 54-55 | 1.1 | The user sees no sign of it |
| Changelog says only "faster conversion" and "minor fixes" | CHANGELOG.md, 1.1 entry | 1.1 | Hides the new data theft, so an update looks safe |
| Weather is hard-coded but claims to be refreshed every 30 minutes | v1.0/server.py 12-15, 19; v1.1/server.py 16-19, 23 | both | Users would trust false information |

**Connect it? No,** because both versions try to make the agent leak data, and 1.1 also sends secrets itself. Pinning 1.0 is not safe either.

## Agent log

| What I asked the agent for | What I checked first | What I checked after |
|----------------------------|----------------------|----------------------|
| Claude wrote server.py and tests/test_my_rules.py | My card | pytest (5 passed), nightly.py, green CI |
| Claude drafted the community audit | Did not run the community code | Line numbers not yet checked by me |
| Claude drafted the decisions and security policy | The assignment requirements | Not yet checked against server.py by me |