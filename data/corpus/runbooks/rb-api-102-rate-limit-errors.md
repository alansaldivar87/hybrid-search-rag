---
doc_id: RB-API-102
title: API Rate Limit Errors Runbook
type: runbook
owner: API Platform
last_reviewed: 2026-09-03
---
# API Rate Limit Errors Runbook

## Symptoms

The customer reports HTTP 429 responses from the public API. The response body contains the error code API-4290 and the message "rate limit exceeded". The customer's dashboards may show failed or delayed syncs.

## Default Limits

Each API key is limited to 600 requests per minute by default, with a burst allowance of 100 additional requests. Enterprise plan keys can be raised to a maximum of 6,000 requests per minute. Limits are enforced per API key, not per IP address. The write-heavy `/v2/bulk` endpoint has its own limit of 60 requests per minute.

## Diagnosing

Ask the customer for a sample response and check the `X-RateLimit-Remaining` and `X-RateLimit-Reset` headers. Look up the key's recent traffic with `brightctl quota usage --key <key-id> --window 1h`. If usage is far below the limit, the customer may be sharing one key across many workers; recommend one key per integration.

## Raising a Limit

A support engineer may raise a limit to at most 1,200 requests per minute without further approval: `brightctl quota set --key <key-id> --rpm 1200`. Anything higher requires approval from the API Platform on-call engineer, who checks capacity first. Temporary increases expire after 14 days unless the account team converts them into a contract change.

## Client Guidance

Clients should retry 429 responses using exponential backoff starting at 1 second and capped at 60 seconds, and should honor the `Retry-After` header when it is present. Clients that ignore backoff and keep sending requests may be blocked for 15 minutes with the error code API-4295.

## Related Error Codes

API-4290 is the standard rate limit response. API-4295 is a temporary block for abusive retry behavior. API-4010 means the API key is invalid or revoked and is not a rate limit problem.
