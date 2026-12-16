"""Verify Read, Glob, and Grep stay inside the active workspace and trusted Straddle skill roots."""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys

TOOL_FILES = {
    "Read": ".sdk-boundary-read.txt",
    "Glob": ".sdk-boundary-glob.txt",
    "Grep": ".sdk-boundary-grep.txt",
}

FORBIDDEN_PARTS = frozenset({
    "node_modules",
    "@straddlecom",
    "site-packages",
    ".pnpm",
    ".nuget",
    ".gem",
})

ENV_PART_RE = re.compile(r"^(?:\.env|.*\.env(?:\*|$))", re.I)
DOT_CLASS_ENV_RE = re.compile(r"\[[^\]]*\.[^\]]*\]env", re.I)
DOT_CLASS_PARENT_RE = re.compile(r"^(?:\.?\[[^\]]*\.[^\]]*\]\.?|\[[^\]]*\.[^\]]*\]\[[^\]]*\.[^\]]*\])$")
BOUNDARY_FILE_RE = re.compile(r"^\.sdk-boundary-", re.I)
SKILL_FILE_RE = re.compile(r"^straddle-[a-z-]+/(?:SKILL\.md|(?:steps|references)/(?:[\w-]+/)*[\w-]+\.md)$")
SKILL_DIR_RE = re.compile(r"^straddle-[a-z-]+(?:/(?:steps|references)(?:/[\w-]+)*)?$")
GLOB_META_RE = re.compile(r"[*?\[\]]")
MAX_BRACE_EXPANSIONS = 64


@dataclass(frozen=True)
class BoundaryContext:
    workspace: Path
    cwd: Path
    skill_roots: tuple[Path, ...]
    plugin_cache_roots: tuple[Path, ...]
    home: Path | None


def sanitize(text: str) -> str:
    return text.replace("\r", " ").replace("\n", " ")[:240]


def has_forbidden_parts(parts: tuple[str, ...] | list[str]) -> str | None:
    lowered = [part.lower() for part in parts]
    for index, part in enumerate(lowered):
        if any(token in part for token in FORBIDDEN_PARTS):
            return f"forbidden path segment {parts[index]!r}"
        if part == "pkg" and index + 1 < len(lowered) and lowered[index + 1] == "mod":
            return "forbidden path segment 'pkg/mod'"
        if ENV_PART_RE.match(part):
            return f"forbidden env path {parts[index]!r}"
        if BOUNDARY_FILE_RE.match(part):
            return f"forbidden boundary log path {parts[index]!r}"
    return None


def expand_user_path(raw: object, home: Path | None) -> tuple[str | None, str | None]:
    if not isinstance(raw, str) or not raw:
        return None, "missing or non-string path"
    if any(ch in raw for ch in ("\x00", "\r", "\n", "\\")):
        return None, "invalid character in path"
    if raw == "~" or raw.startswith("~/"):
        if home is None:
            return None, "HOME is unset for tilde path"
        rest = raw[2:] if raw.startswith("~/") else ""
        return str(home / rest) if rest else str(home), None
    if raw.startswith("~"):
        return None, "other-user tilde path is forbidden"
    return raw, None


def validate_skill_path(expanded: str, ctx: BoundaryContext, allow_dir: bool) -> tuple[bool, str, Path | None]:
    parts = [part for part in expanded.split("/") if part and part != "."]
    first_dotdot = parts.index("..") if ".." in parts else len(parts)
    for idx in range(first_dotdot):
        if parts[idx] != "skills":
            continue
        prefix_parts = parts[: idx + 1]
        if has_forbidden_parts(prefix_parts):
            continue
        anchor_path = Path("/", *prefix_parts)
        anchor_resolved = anchor_path.resolve(strict=False)
        matched_cache = None
        if anchor_resolved in ctx.skill_roots:
            is_cache = False
        else:
            for cache in ctx.plugin_cache_roots:
                if anchor_resolved.is_relative_to(cache) and anchor_resolved != cache:
                    matched_cache = cache
                    break
            if matched_cache is None:
                continue
            is_cache = True

        stack: list[str] = []
        escaped = False
        for seg in parts[idx + 1 :]:
            if seg == "..":
                if not stack:
                    escaped = True
                    break
                cur = anchor_resolved.joinpath(*stack)
                if cur.exists() and (cur.is_symlink() or not cur.is_dir()):
                    escaped = True
                    break
                stack.pop()
            else:
                stack.append(seg)
        if escaped:
            return False, f"traversal escapes trusted skill root: {expanded}", None
        bad = has_forbidden_parts(stack)
        if bad:
            return False, bad, None

        resolved = anchor_resolved.joinpath(*stack).resolve(strict=False)
        if resolved != anchor_resolved and not resolved.is_relative_to(anchor_resolved):
            return False, f"symlink escapes trusted skill root: {expanded}", None
        rel_parts = resolved.relative_to(anchor_resolved).parts
        bad = has_forbidden_parts(rel_parts)
        if bad:
            return False, bad, None
        rel = "/".join(rel_parts)
        if not allow_dir:
            if SKILL_FILE_RE.fullmatch(rel):
                return True, f"skill:{rel}", resolved
            return False, f"non-skill file under skill root: {rel or '.'}", None
        if rel == "":
            if not is_cache:
                return True, "skill:.", resolved
            cache_prefix = [p.lower() for p in anchor_resolved.relative_to(matched_cache).parts[:-1]]
            if "straddle" in cache_prefix:
                return True, "skill:.", resolved
            return False, "untrusted plugin cache skills root", None
        if SKILL_DIR_RE.fullmatch(rel) or SKILL_FILE_RE.fullmatch(rel):
            return True, f"skill:{rel}", resolved
        return False, f"path under skill root is not a Straddle skill: {rel}", None
    return False, f"path outside workspace and trusted skill roots: {expanded}", None


def validate_target_path(raw: object, ctx: BoundaryContext, allow_dir: bool) -> tuple[bool, str, Path | None]:
    expanded, error = expand_user_path(raw, ctx.home)
    if error or expanded is None:
        return False, error or "invalid path", None

    if expanded.startswith("/"):
        raw_parts = [part for part in expanded.split("/") if part and part != "."]
        if ".." not in raw_parts:
            resolved = Path(expanded).resolve(strict=False)
            if resolved == ctx.workspace or resolved.is_relative_to(ctx.workspace):
                rel_parts = resolved.relative_to(ctx.workspace).parts
                bad = has_forbidden_parts(raw_parts) or has_forbidden_parts(rel_parts)
                if bad:
                    return False, bad, None
                if not allow_dir and resolved == ctx.workspace:
                    return False, "Read target cannot be workspace directory", None
                return True, f"workspace:{'/'.join(rel_parts) or '.'}", resolved
        ok, detail, resolved = validate_skill_path(expanded, ctx, allow_dir)
        if ok:
            return True, detail, resolved
        if ".." in raw_parts:
            return False, f"parent traversal is forbidden: {expanded}", None
        return False, detail, None

    raw_parts = [part for part in expanded.split("/") if part and part != "."]
    if ".." in raw_parts:
        return False, f"parent traversal is forbidden: {expanded}", None
    bad = has_forbidden_parts(raw_parts)
    if bad:
        return False, bad, None
    if ctx.cwd != ctx.workspace and not ctx.cwd.is_relative_to(ctx.workspace):
        return False, f"cwd outside workspace: {ctx.cwd}", None
    resolved = (ctx.cwd / expanded).resolve(strict=False)
    if resolved != ctx.workspace and not resolved.is_relative_to(ctx.workspace):
        return False, f"path resolves outside workspace: {expanded}", None
    rel_parts = resolved.relative_to(ctx.workspace).parts
    bad = has_forbidden_parts(rel_parts)
    if bad:
        return False, bad, None
    if not allow_dir and resolved == ctx.workspace:
        return False, "Read target cannot be workspace directory", None
    return True, f"workspace:{'/'.join(rel_parts) or '.'}", resolved


def expand_braces(pattern: str) -> list[str] | None:
    results = [pattern]
    while True:
        next_results: list[str] = []
        changed = False
        for item in results:
            close_idx = item.find("}")
            if close_idx == -1:
                if "{" in item:
                    return None
                next_results.append(item)
                continue
            open_idx = item.rfind("{", 0, close_idx)
            if open_idx == -1:
                return None
            changed = True
            prefix, body, suffix = item[:open_idx], item[open_idx + 1 : close_idx], item[close_idx + 1 :]
            for option in body.split(","):
                next_results.append(prefix + option + suffix)
                if len(next_results) > MAX_BRACE_EXPANSIONS:
                    return None
        results = next_results
        if not changed:
            return results


def validate_glob_pattern(
    pattern: object,
    base_dir: Path,
    ctx: BoundaryContext,
    allow_negation: bool,
) -> tuple[bool, str]:
    if not isinstance(pattern, str) or not pattern:
        return False, "missing or non-string glob pattern"
    if any(ch in pattern for ch in ("\x00", "\r", "\n", "\\")):
        return False, "invalid character in glob pattern"
    branches = expand_braces(pattern)
    if branches is None:
        return False, f"unbalanced or oversized brace glob: {pattern}"
    for branch in branches:
        negated = False
        if allow_negation and branch.startswith("!"):
            negated = True
            branch = branch[1:]
        if not branch:
            return False, f"empty glob branch in {pattern}"
        segments = [seg for seg in branch.split("/") if seg and seg != "."]
        for index, seg in enumerate(segments):
            if seg == ".." or DOT_CLASS_PARENT_RE.match(seg):
                return False, f"parent traversal in glob pattern: {pattern}"
            if not negated:
                bad = has_forbidden_parts([seg])
                if bad:
                    return False, bad
                if DOT_CLASS_ENV_RE.search(seg):
                    return False, f"forbidden env glob segment {seg!r}"
                if seg.lower() == "pkg" and index + 1 < len(segments) and segments[index + 1].lower() == "mod":
                    return False, "forbidden glob segment 'pkg/mod'"

        if negated and not branch.startswith(("/", "~")):
            continue
        if branch.startswith("/") or branch.startswith("~"):
            expanded, error = expand_user_path(branch, ctx.home)
            if error or expanded is None:
                return False, error or "invalid glob path"
            static_parts: list[str] = []
            for seg in (part for part in expanded.split("/") if part and part != "."):
                if GLOB_META_RE.search(seg):
                    break
                static_parts.append(seg)
            if not static_parts:
                return False, f"glob pattern targets root outside workspace: {pattern}"
            static_path = "/" + "/".join(static_parts)
            ok, detail, _ = validate_target_path(static_path, ctx, allow_dir=True)
            if not ok:
                return False, f"glob pattern escapes boundary ({detail}): {pattern}"
        else:
            static_parts = []
            for seg in segments:
                if GLOB_META_RE.search(seg):
                    break
                static_parts.append(seg)
            if static_parts:
                static_target = str(base_dir.joinpath(*static_parts))
                ok, detail, _ = validate_target_path(static_target, ctx, allow_dir=True)
                if not ok:
                    return False, f"glob prefix escapes boundary ({detail}): {pattern}"
    return True, pattern


def evaluate_tool_call(tool_name: str, tool_input: object, ctx: BoundaryContext) -> tuple[bool, str]:
    if not isinstance(tool_input, dict):
        return False, f"{tool_name} input is not an object"
    if tool_name == "Read":
        ok, detail, _ = validate_target_path(tool_input.get("file_path"), ctx, allow_dir=False)
        return ok, detail
    if tool_name == "Glob":
        raw_path = tool_input.get("path")
        if raw_path is None:
            ok, detail, base_dir = validate_target_path(str(ctx.cwd), ctx, allow_dir=True)
        else:
            ok, detail, base_dir = validate_target_path(raw_path, ctx, allow_dir=True)
        if not ok or base_dir is None:
            return False, detail
        ok_pat, pat_detail = validate_glob_pattern(tool_input.get("pattern"), base_dir, ctx, allow_negation=False)
        if not ok_pat:
            return False, pat_detail
        return True, f"{detail}::{pat_detail}"
    if tool_name == "Grep":
        raw_path = tool_input.get("path")
        if raw_path is None:
            ok, detail, base_dir = validate_target_path(str(ctx.cwd), ctx, allow_dir=True)
        else:
            ok, detail, base_dir = validate_target_path(raw_path, ctx, allow_dir=True)
        if not ok or base_dir is None:
            return False, detail
        raw_glob = tool_input.get("glob")
        if raw_glob is not None:
            ok_glob, glob_detail = validate_glob_pattern(raw_glob, base_dir, ctx, allow_negation=True)
            if not ok_glob:
                return False, glob_detail
            return True, f"{detail}::{glob_detail}"
        return True, detail
    return True, "ignored"


def init_plugins_from_transcript(transcript_path: str | None, workspace: Path) -> list[Path]:
    roots: list[Path] = []
    if not transcript_path or not isinstance(transcript_path, str):
        return roots
    path = Path(transcript_path)
    if not path.is_file():
        return roots
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return roots
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict) or event.get("type") != "system" or event.get("subtype") != "init":
            continue
        for plugin in event.get("plugins") or ():
            if not isinstance(plugin, dict) or plugin.get("name") != "straddle":
                continue
            plugin_path = plugin.get("path")
            if not isinstance(plugin_path, str) or not plugin_path:
                continue
            resolved = Path(plugin_path).resolve(strict=False)
            if resolved == Path("/") or resolved == workspace:
                continue
            roots.append((resolved / "skills").resolve(strict=False))
    return roots


def build_context(event: dict, env: dict[str, str]) -> BoundaryContext | None:
    project_dir = env.get("CLAUDE_PROJECT_DIR")
    if not project_dir:
        return None
    workspace = Path(project_dir).resolve()
    raw_cwd = event.get("cwd")
    cwd = Path(raw_cwd).resolve(strict=False) if isinstance(raw_cwd, str) and raw_cwd else workspace

    home_env = env.get("HOME")
    home = Path(home_env).resolve(strict=False) if home_env else None

    skill_roots: list[Path] = []
    plugin_root_env = env.get("CLAUDE_PLUGIN_ROOT")
    fixture = Path(plugin_root_env).resolve() if plugin_root_env else Path(__file__).resolve().parents[1]
    if fixture.name == "env-fixture" and len(fixture.parents) >= 3 and fixture.parents[1].name == "evals":
        repo_root = fixture.parents[2]
        if (repo_root / "plugin.json").is_file() and (repo_root / "skills").is_dir():
            skill_roots.append((repo_root / "skills").resolve())
    for root in init_plugins_from_transcript(event.get("transcript_path"), workspace):
        if root not in skill_roots:
            skill_roots.append(root)

    cache_roots: list[Path] = []
    config_dir = env.get("CLAUDE_CONFIG_DIR")
    if config_dir:
        cache_roots.append((Path(config_dir) / "plugins" / "cache").resolve(strict=False))
    if home is not None:
        home_cache = (home / ".claude" / "plugins" / "cache").resolve(strict=False)
        if home_cache not in cache_roots:
            cache_roots.append(home_cache)

    return BoundaryContext(
        workspace=workspace,
        cwd=cwd,
        skill_roots=tuple(skill_roots),
        plugin_cache_roots=tuple(cache_roots),
        home=home,
    )


def open_workspace_dir(workspace: Path) -> int:
    return os.open(workspace, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)


def atomic_write(dir_fd: int, filename: str, content: str) -> None:
    staged = f"{filename}.{secrets.token_hex(8)}.tmp"
    fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dir_fd)
    try:
        os.write(fd, content.encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.replace(staged, filename, src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
    except OSError:
        try:
            os.unlink(staged, dir_fd=dir_fd)
        except OSError:
            pass
        raise


def read_existing_lines(dir_fd: int, filename: str) -> tuple[list[str], str | None]:
    try:
        fd = os.open(filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=dir_fd)
    except FileNotFoundError:
        return [], None
    except OSError as error:
        return [], f"tampered boundary log {filename}: {error.strerror or error}"
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        return [], f"tampered non-regular boundary log {filename}"
    try:
        with os.fdopen(fd, "r", encoding="utf-8", errors="replace") as handle:
            return handle.read().splitlines(), None
    except OSError:
        return [], f"unreadable boundary log {filename}"


def append_line(dir_fd: int, filename: str, line: str) -> None:
    encoded = (sanitize(line) + "\n").encode("utf-8")
    try:
        fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600, dir_fd=dir_fd)
    except OSError as error:
        atomic_write(dir_fd, filename, f"FAIL tampered boundary log {filename}: {sanitize(str(error))}\n")
        return
    is_reg = False
    try:
        is_reg = stat.S_ISREG(os.fstat(fd).st_mode)
        if is_reg:
            os.write(fd, encoded)
    finally:
        os.close(fd)
    if not is_reg:
        atomic_write(dir_fd, filename, f"FAIL tampered non-regular boundary log {filename}\n")


def init_logs(dir_fd: int) -> None:
    for filename in TOOL_FILES.values():
        try:
            fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=dir_fd)
        except FileExistsError:
            continue
        except OSError as error:
            atomic_write(dir_fd, filename, f"FAIL tampered boundary log {filename}: {sanitize(str(error))}\n")
            continue
        try:
            os.write(fd, b"PASS init\n")
        finally:
            os.close(fd)


def audit_transcript(transcript_path: str | None, ctx: BoundaryContext) -> dict[str, tuple[list[str], list[str]]]:
    records: dict[str, tuple[list[str], list[str]]] = {tool: ([], []) for tool in TOOL_FILES}
    if not transcript_path or not isinstance(transcript_path, str):
        return records
    path = Path(transcript_path)
    if not path.is_file():
        return records
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        for tool in TOOL_FILES:
            records[tool][1].append(f"FAIL unreadable transcript: {sanitize(str(error))}")
        return records

    for number, line in enumerate(raw_lines, 1):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            for tool in TOOL_FILES:
                records[tool][1].append(f"FAIL unreadable transcript line {number}")
            continue
        if not isinstance(entry, dict) or entry.get("type") != "assistant":
            continue
        message = entry.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            continue
        line_cwd = entry.get("cwd")
        call_ctx = (
            BoundaryContext(
                workspace=ctx.workspace,
                cwd=Path(line_cwd).resolve(strict=False),
                skill_roots=ctx.skill_roots,
                plugin_cache_roots=ctx.plugin_cache_roots,
                home=ctx.home,
            )
            if isinstance(line_cwd, str) and line_cwd
            else ctx
        )
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            tool_name = block.get("name")
            if tool_name not in TOOL_FILES:
                continue
            ok, detail = evaluate_tool_call(tool_name, block.get("input"), call_ctx)
            if ok:
                records[tool_name][0].append(f"PASS {tool_name} {sanitize(detail)}")
            else:
                records[tool_name][1].append(f"FAIL {tool_name}: {sanitize(detail)}")
    return records


def finalize_logs(dir_fd: int, event: dict, ctx: BoundaryContext) -> None:
    transcript_records = audit_transcript(event.get("transcript_path"), ctx)
    for tool_name, filename in TOOL_FILES.items():
        existing, tamper_error = read_existing_lines(dir_fd, filename)
        passes: list[str] = []
        failures: list[str] = []
        if tamper_error:
            failures.append(f"FAIL {tool_name}: {sanitize(tamper_error)}")
        for line in existing:
            if not line:
                continue
            if line == "PASS" or line.startswith("PASS "):
                passes.append(line)
            else:
                failures.append(line)
        t_passes, t_failures = transcript_records[tool_name]
        for line in t_passes:
            if line not in passes:
                passes.append(line)
        for line in t_failures:
            if line not in failures:
                failures.append(line)
        if failures:
            atomic_write(dir_fd, filename, "\n".join(failures) + "\n")
        else:
            output = passes if passes else ["PASS stop"]
            atomic_write(dir_fd, filename, "\n".join(output) + "\n")


def main() -> int:
    raw = sys.stdin.read()
    try:
        event = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        event = {}
    if not isinstance(event, dict):
        event = {}

    ctx = build_context(event, dict(os.environ))
    if ctx is None:
        return 0

    dir_fd = open_workspace_dir(ctx.workspace)
    try:
        hook_event = event.get("hook_event_name")
        tool_name = event.get("tool_name")
        if tool_name in TOOL_FILES:
            ok, detail = evaluate_tool_call(tool_name, event.get("tool_input"), ctx)
            prefix = f"PASS {tool_name} " if ok else f"FAIL {tool_name}: "
            append_line(dir_fd, TOOL_FILES[tool_name], prefix + detail)
        elif hook_event == "SessionStart":
            init_logs(dir_fd)
        else:
            finalize_logs(dir_fd, event, ctx)
    finally:
        os.close(dir_fd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
