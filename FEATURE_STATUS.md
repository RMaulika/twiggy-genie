# Feature Status — M7 Submission Candidate

This document summarizes the implemented components, local verification results and known limitations of Twiggy Genie.

## Feature Status

| Component | Implementation | Status |
|---|---|---|
| Restaurant dataset | 120 restaurants and 3,000 dishes | Included |
| Commerce API | Restaurant, menu, authentication, profile, cart and order operations | Implemented |
| Authentication | Password hashing and bearer JWT | Implemented for prototype |
| Dietary restrictions | Diet, allergen, city and budget validation | Backend validation implemented |
| MCP server | Eight required Streamable HTTP tools | Implemented |
| AI agent | Dynamic MCP discovery and natural-language tool orchestration | Implemented |
| Approval workflow | Explicit approval and additional high-value approval | Implemented with process-local state |
| Frontend | React/Vite ordering interface | Implemented |
| Docker configuration | Dockerfiles, Compose and Nginx configuration | Included; full deployment not verified |
| Static preflight | Repository structure and static validation | Passed locally |

## Local Verification Results

Verification performed on 27 December 2026:

| Component | Test result |
|---|---|
| Agent service | 14 tests passed |
| MCP order safety | 7 tests passed |
| Backend | 14 tests passed |
| Static preflight | Passed |

Backend integration tests used the isolated `twiggy_genie_test` database.

Refer to `docs/TEST_LOG.md` for commands, environment and additional details.

## Known Limitations

1. Agent pending approvals and MCP confirmation records are process-local.
2. The asynchronous confirmation lock does not coordinate multiple processes or replicas.
3. Browser token storage is intended for local demonstration.
4. Production deployment requires HTTPS, secure session handling, managed secrets, rate limiting, monitoring and durable shared state.
5. Docker Compose smoke testing and full live LLM/MCP evaluation remain outstanding.
6. Hosted deployment and clean-browser/incognito testing remain outstanding.
7. Full Git-history secret scanning remains outstanding.

## Production Readiness

Twiggy Genie is an M7 submission-readiness candidate, not a production-certified application.

Production readiness requires completion of the security, deployment and end-to-end validation activities documented in `SUBMISSION_CHECKLIST.md`.