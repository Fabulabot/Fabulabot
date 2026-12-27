#!/usr/bin/env python3
"""Fabulabot auto-sync fallback hook for Antigravity.

Tracks substantive edits/commands in the current turn via PreInvocation &
PostToolUse, and gently prompts the agent once on Stop if changes were made
without calling nebula_append_event.
"""

import hashlib
import shlex
import tempfile
import json
import os
import re
import sys
from pathlib import Path

MUTATING_TOOLS = {
    "write_file",
    "edit_file",
    "write_to_file",
    "replace_file_content",
    "multi_replace_file_content",
}

SKIP_SYNC_RE = re.compile(r"(不用同步|不要同步|无需同步|别同步|skip\s*sync|no\s*sync)", re.IGNORECASE)


# Keep only turn flags. Never persist commands, prompts, paths or MCP payloads.
def state_file_path(payload: dict) -> Path:
    conv_id = payload.get("conversationId") or payload.get("artifactDirectoryPath")
    if not conv_id:
        raise ValueError("missing conversation identity")
    key = hashlib.sha256(str(conv_id).encode()).hexdigest()
    base = Path.home() / ".cache" / "fabula-sync-guard"
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    if base.is_symlink() or base.stat().st_uid != os.getuid() or base.stat().st_mode & 0o077:
        raise ValueError("unsafe cache")
    return base / (key + ".json")


def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"dirty": False, "synced": False, "reminded": False}


def save_state(path: Path, state: dict) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(state, f)
    os.replace(f.name, path)


def readonly_stage(words):
    if not words:
        return False
    name, args = words[0], words[1:]
    if name == "git":
        return bool(args) and args[0] in {"status", "diff", "log", "show", "rev-parse", "ls-files"} and not any(
            x.startswith(("--output", "--ext-diff", "--textconv", "--exec", "--config-env", "--open-files-in-pager")) for x in args
        )
    if name == "find":
        return not any(x in {"-exec", "-execdir", "-delete", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls"} for x in args)
    if name == "rg":
        return not any(x.startswith(("--pre", "--hostname-bin")) for x in args)
    if name == "sort":
        return not any(x.startswith("--output") or re.match(r"^-[^-]*o", x) for x in args)
    return name in {"ls", "cat", "head", "tail", "grep", "egrep", "fgrep", "pwd", "echo",
                    "which", "type", "stat", "wc", "file", "printenv", "uname", "whoami", "cut", "tr"}


def is_mutating_command(args: dict) -> bool:
    cmd = str(args.get("CommandLine") or args.get("command") or "").strip()
    if not cmd:
        return False
    if any(s in cmd for s in ("\n", "\r", "`", "$(", "${", "<(", ">(")):
        return True
    # Drop only literal stderr suppression. Tokenize once so quoted pipes stay in patterns.
    cmd = re.sub(r"(?<!\S)2\s*>\s*/dev/null(?=\s|\||$)", " ", cmd)
    try:
        lex = shlex.shlex(cmd, posix=True, punctuation_chars="|&;<>();")
        lex.whitespace_split = True
        lex.commenters = ""
        stage = []
        for token in lex:
            if token == "|":
                if not readonly_stage(stage):
                    return True
                stage = []
            elif re.fullmatch(r"[|&;<>();]+", token):
                return True
            else:
                stage.append(token)
        return not readonly_stage(stage)
    except ValueError:
        return True


def has_conflict(value):
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return False
    if isinstance(value, dict):
        return value.get("conflict") is True or value.get("isError") is True or any(
            has_conflict(value.get(k)) for k in ("result", "structuredContent", "content", "text") if k in value
        )
    return isinstance(value, list) and any(map(has_conflict, value))


def handle_pre_invocation(payload: dict, path: Path) -> dict:
    if int(payload.get("invocationNum") or 0) == 0:
        save_state(path, {"dirty": False, "synced": False, "reminded": False})
    return {}


def handle_post_tool_use(payload: dict, path: Path) -> dict:
    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    tool_args = tool_call.get("args") or {}
    tool_error = payload.get("error")

    state = load_state(path)

    if "nebula_append_event" in tool_name:
        if any(has_conflict(payload.get(k)) for k in ("toolResponse", "toolResult", "result", "response", "output")):
            state["reminded"] = True  # Do not prompt an automatic retry after a conflict.
            save_state(path, state)
        elif not tool_error:
            state["synced"] = True
            state["dirty"] = False
            save_state(path, state)
        return {}

    if tool_error:
        return {}

    if tool_name in MUTATING_TOOLS:
        target_path = str(tool_args.get("Path") or tool_args.get("TargetFile") or "")
        if ".cache/fabula-sync-guard/" not in target_path:
            state.update(dirty=True, synced=False)
            save_state(path, state)
    elif tool_name == "run_command" and is_mutating_command(tool_args):
        state.update(dirty=True, synced=False)
        save_state(path, state)

    return {}


def handle_stop(payload: dict, path: Path) -> dict:
    if payload.get("terminationReason") != "NO_TOOL_CALL":
        return {"decision": "allow"}

    if payload.get("continuationActive"):
        return {"decision": "allow"}

    last_user_input = str(payload.get("lastUserInput") or "")
    if SKIP_SYNC_RE.search(last_user_input):
        return {"decision": "allow"}

    state = load_state(path)
    if not state.get("dirty") or state.get("synced") or state.get("reminded"):
        return {"decision": "allow"}

    state["reminded"] = True
    save_state(path, state)
    return {
        "decision": "continue",
        "reason": (
            "Fabulabot 自动同步兜底检查：本轮产生了文件或命令变更，但尚未调用 nebula_append_event。"
            "请对照 Fabulabot 自动同步规范自检：若用户已授权、未发生待审冲突且本次包含需跨会话留存的决策、进度跃迁、里程碑或核验结论，"
            "且 nebula_* MCP 工具可用，请立即调用 nebula_append_event 同步（按规则划分 Event / State / Memory，"
            "确保 evidence_excerpt 为 summary 逐字连续子串）；若仅为临时探索、无关任务或 MCP 不可用，则无需写入，直接简短收尾即可。"
        ),
    }


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return

    event = payload.get("hookEventName") or ""
    path = state_file_path(payload)

    if event == "PreInvocation":
        out = handle_pre_invocation(payload, path)
    elif event == "PostToolUse":
        out = handle_post_tool_use(payload, path)
    elif event == "Stop":
        out = handle_stop(payload, path)
    else:
        out = {}

    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("{}")
