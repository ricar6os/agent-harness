#!/usr/bin/env python3
"""Print the tool, model and reasoning effort of the agent run that calls this script.

Usage:
  scripts/agent-info.py     # from the agent's shell tool; prints YAML for `created_by` and the
                            # values of an `Implemented by:` line in an OpenSpec plan.md

An agent cannot see its own reasoning effort, so it must not write it from memory. This script
reads what the agent tool itself records for the running session:

  Claude Code  CLAUDE_EFFORT (the effort of the current turn) and the model of the last reply in
               the session transcript, <config dir>/projects/*/<CLAUDE_CODE_SESSION_ID>.jsonl
  Codex        the last `turn_context` of the session rollout,
               <CODEX_HOME>/sessions/**/rollout-*-<CODEX_THREAD_ID>.jsonl

Any value it cannot read is printed as "unknown". It always exits 0.
"""
import glob
import json
import os
import sys

UNKNOWN = "unknown"


def last_json_lines(path, marker):
    """Parsed lines of a JSONL file that contain `marker`, last first."""
    found = []
    try:
        with open(path, encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if marker in line:
                    found.append(line)
    except OSError:
        return []
    out = []
    for line in reversed(found):
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def claude_code(env):
    effort = env.get("CLAUDE_EFFORT") or UNKNOWN
    model = UNKNOWN
    session = env.get("CLAUDE_CODE_SESSION_ID")
    config_dir = env.get("CLAUDE_CONFIG_DIR") or os.path.join(env.get("HOME", ""), ".claude")
    if session:
        for path in glob.glob(os.path.join(config_dir, "projects", "*", session + ".jsonl")):
            for entry in last_json_lines(path, '"model"'):
                name = (entry.get("message") or {}).get("model")
                if isinstance(name, str) and name and not name.startswith("<"):
                    model = name
                    break
            if model != UNKNOWN:
                break
    return "Claude Code", model, effort


def codex(env):
    thread = env["CODEX_THREAD_ID"]
    home = env.get("CODEX_HOME") or os.path.join(env.get("HOME", ""), ".codex")
    pattern = os.path.join(home, "sessions", "**", "rollout-*-%s.jsonl" % thread)
    for path in glob.glob(pattern, recursive=True):
        for entry in last_json_lines(path, '"turn_context"'):
            payload = entry.get("payload") or {}
            if entry.get("type") == "turn_context":
                return "Codex", payload.get("model") or UNKNOWN, payload.get("effort") or UNKNOWN
    return "Codex", UNKNOWN, UNKNOWN


def detect(env):
    if env.get("CODEX_THREAD_ID"):
        return codex(env)
    if env.get("CLAUDE_CODE_SESSION_ID") or env.get("CLAUDE_EFFORT"):
        return claude_code(env)
    return UNKNOWN, UNKNOWN, UNKNOWN


def main():
    tool, model, effort = detect(os.environ)
    for key, value in (("tool", tool), ("model", model), ("reasoning_effort", effort)):
        sys.stdout.write("%s: %s\n" % (key, json.dumps(value)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
