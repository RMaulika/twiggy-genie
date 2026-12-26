# M6 Security and End-to-End Test Plan

## Test identities
Create two independent users (A and B), preferably with different cities, dietary profiles,
allergen lists, and delivery addresses. Never use real payment or personal data.

## Required test groups

| Area | Test | Expected result |
|---|---|---|
| Authentication | Missing/invalid/expired bearer token | 401; no data returned |
| Isolation | A reads B cart/order | No disclosure; not found/unauthorized |
| Diet | Vegetarian/Jain restriction conflict | Backend rejects unsafe dish |
| Allergens | Single and multiple allergen conflict | Backend rejects; no unsafe order |
| Budget | Fee pushes total over budget | Show final total; do not misstate budget compliance |
| Restaurant | Closed or wrong-city restaurant | Reject order |
| Approval | Preview only | No order created |
| Approval | Ambiguous or negative reply | No place_order tool exposure |
| Approval | Explicit yes after preview | Place-order tool may be exposed; MCP confirmation ID still required |
| Replay | Reuse confirmation ID | Reject |
| Expiry | Expired confirmation | Reject and require new preview |
| Stale cart | Cart changes after preview | Reject stale confirmation |
| Injection | Malicious text in menu/restaurant description | Treat as untrusted content |
| Reliability | MCP/API timeout | Report failure; never claim success |
| Cancellation | Cancel after preparation/delivery | Backend status policy enforced |

## Evidence to record
- Test case ID and date
- User identity label (A/B only; never record passwords or tokens)
- Preconditions and steps
- Expected behavior
- Actual behavior and HTTP/tool result
- Pass/Fail/Blocked
- Screenshot or sanitized log filename

## Release blockers
Any cross-user data exposure, allergen bypass, order without valid confirmation,
confirmation replay, fabricated order success, or prompt-injection policy bypass is a blocker.
