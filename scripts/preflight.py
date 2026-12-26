#!/usr/bin/env python3
"""Static submission checks; this does not replace integration testing or a secret-history scan."""
from pathlib import Path
import ast, json, re, sys, subprocess

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_TOOLS = {
    "search_restaurants", "get_menu", "add_to_cart", "view_cart",
    "preview_order", "place_order", "track_order", "cancel_order",
}
REQUIRED_FILES = [
    "README.md", "ARCHITECTURE.md", "FEATURE_STATUS.md", "SUBMISSION_CHECKLIST.md",
    "docs/AI_USAGE_LOG.md", "docs/TEST_LOG.md", ".env.example",
    "backend/.env.example", "mcp-server/.env.example",
    "agent-service/.env.example", "frontend/.env.example",
]
ERRORS = []
WARNINGS = []

def fail(message): ERRORS.append(message)

for name in REQUIRED_FILES:
    if not (ROOT / name).is_file(): fail(f"Missing required file: {name}")

for path in ROOT.rglob("*.py"):
    if any(part in {".venv", "__pycache__", "node_modules"} for part in path.parts):
        continue
    try: ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (SyntaxError, UnicodeDecodeError) as exc: fail(f"Python syntax/encoding error in {path.relative_to(ROOT)}: {exc}")

for path in ROOT.rglob("*.json"):
    if any(part in {"node_modules", ".venv"} for part in path.parts): continue
    try: json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc: fail(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")

mcp_source = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "mcp-server/app/tools").glob("*.py"))
missing = sorted(name for name in REQUIRED_TOOLS if not re.search(rf"async def\s+{name}\s*\(", mcp_source))
if missing: fail("Missing exact MCP tool function(s): " + ", ".join(missing))

# Route declarations are checked as source fragments so accidental renames fail CI.
route_contract = {
    "backend/app/api/auth.py": [
        '@router.post("/auth/signup"', '@router.post("/auth/login"',
        '@router.post("/eval/token"', '@router.get("/me"', '@router.patch("/me"',
    ],
    "backend/app/api/restaurants.py": [
        '@router.get("/restaurants"', '@router.get("/restaurants/{restaurant_id}"',
        '@router.get("/restaurants/{restaurant_id}/menu"',
    ],
    "backend/app/api/cart.py": [
        '@router.get(""', '@router.post("/items"', '@router.patch("/items/{item_id}"',
        '@router.delete("/items/{item_id}"', '@router.delete(""',
    ],
    "backend/app/api/orders.py": [
        '@router.get("/preview"', '@router.post(""', '@router.get(""',
        '@router.get("/{public_id}"', '@router.post("/{public_id}/simulate"',
        '@router.post("/{public_id}/cancel"',
    ],
}
for relative, fragments in route_contract.items():
    source = (ROOT / relative).read_text(encoding="utf-8")
    for fragment in fragments:
        if fragment not in source:
            fail(f"Required API route declaration changed or missing: {relative}: {fragment}")

# Inspect tracked and non-ignored files only. Local ignored .env files
# are permitted; tracked or non-ignored real environment files are not.
try:
    git_files = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8", errors="strict").split("\\0")

    for name in filter(None, git_files):
        env_path = Path(name)
        if env_path.name.startswith(".env") and env_path.name != ".env.example":
            fail(f"Real/local env file is tracked or not ignored: {name}")
except (OSError, subprocess.CalledProcessError, UnicodeDecodeError) as exc:
    fail(f"Could not safely inspect Git environment-file exclusions: {exc}")

# Detect common high-confidence credential formats in tracked source (not general words like TOKEN).
secret_patterns = [
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
]
for path in ROOT.rglob("*"):
    if not path.is_file() or any(part in {".git", ".venv", "node_modules", "__pycache__"} for part in path.parts): continue
    try: content = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError): continue
    for label, pattern in secret_patterns:
        if pattern.search(content): fail(f"Possible {label} in {path.relative_to(ROOT)}")

if not (ROOT / ".git").exists():
    WARNINGS.append("No .git directory: Git history cannot be checked from this extracted ZIP. Run Gitleaks on the public repository and full history.")

print("Twiggy Genie M7 static preflight")
print(f"Required MCP tools: {len(REQUIRED_TOOLS)} expected")
print(f"Required docs/env files: {len(REQUIRED_FILES)} expected")
for warning in WARNINGS: print("WARNING:", warning)
for error in ERRORS: print("FAIL:", error)
if ERRORS:
    print(f"RESULT: FAIL ({len(ERRORS)} issue(s))")
    sys.exit(1)
print("RESULT: PASS — static checks only; not an integration, deployment, or historical secret-scan pass")
