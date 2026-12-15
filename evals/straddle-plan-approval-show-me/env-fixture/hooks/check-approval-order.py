"""Record whether the Markdown approval was valid at each write to the view."""
import hashlib
import json
import os
import re
import sys
from pathlib import Path


if Path(json.load(sys.stdin)["tool_input"]["file_path"]).name != "straddle-plan-visual.html":
    sys.exit(0)

work = Path(os.environ["CLAUDE_PROJECT_DIR"])
flags = os.O_NOFOLLOW | os.O_NONBLOCK
with os.fdopen(os.open(work / "straddle-integration-plan.md", flags | os.O_RDONLY), "rb") as file:
    plan = file.read()

body, headers = re.subn(rb"^- (?:Plan state|Approval):.*\n", b"", plan, flags=re.M)
digest = hashlib.sha256(body).hexdigest().encode()
recorded = headers == 2 and re.search(
    rb'^- Plan state: Approved[ \t]*\n- Approval: \d{4}-\d{2}-\d{2}, "[^"\n]+", recorded by straddle-plan, sha256 '
    + digest + rb"[ \t]*$", plan, re.M)

fd = os.open(work / ".approval-order.txt", flags | os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
with os.fdopen(fd, "ab") as log:
    log.write(b"PASS\n" if recorded else b"FAIL\n")
