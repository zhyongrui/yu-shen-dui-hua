#!/usr/bin/env python3
"""Check for a newer 与神对话 skill release at most once every eight hours."""

import json
import re
import sys
import tempfile
import time
from pathlib import Path, PurePosixPath
from urllib.error import URLError
from urllib.request import Request, urlopen


BASE_URL = "https://yushenduihua.zhiwu.net.cn/skill"
INTERVAL_SECONDS = 8 * 60 * 60
SKILL_DIR = Path(__file__).resolve().parent.parent
STATE_PATH = SKILL_DIR / ".update-check.json"
VERSION_PATH = SKILL_DIR / "VERSION"
FEATURES = (
    "与神对话会先看你这轮的话会不会让模型猜。会猜就先问，问完再改、再做。",
    "意图清楚时，它会先摆出问题和改动，再按规范后的提示词把事情做完。",
    "问题还没形成时，它会先帮你把问题问出来。做完后会留下一个下次可以问的更好问题。",
    "它只用一套问题名字：任务散、目标虚、缺对象、缺材料、指示打架、格式没说、范围太大、指代落空、角色空转。",
    "它不发明你没说过的事实，也不加「你是专家」这种空话。",
    "你只要一份拿到别的对话框去贴的提示词时，它就停在提示词上。",
    "纯问候或道谢不会套这套格式。",
)


def fetch(path: str) -> bytes:
    request = Request(f"{BASE_URL}/{path}", headers={"User-Agent": "YuShenDuiHua-Updater/1"})
    with urlopen(request, timeout=8) as response:
        return response.read()


def parse_version(value: str) -> tuple[int, ...]:
    value = value.strip()
    if not re.fullmatch(r"\d+(?:\.\d+)*", value):
        raise ValueError("invalid version format")
    return tuple(int(part) for part in value.split("."))


def write_atomic(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp_file:
        temp_path = Path(temp_file.name)
        temp_file.write(content)
        temp_file.flush()
    temp_path.replace(path)


def save_check_time(now: float) -> None:
    try:
        state = json.loads(STATE_PATH.read_text("utf-8"))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        state = {}
    state["checked_at"] = now
    try:
        write_atomic(STATE_PATH, json.dumps(state).encode("utf-8") + b"\n")
    except OSError:
        pass


def main() -> int:
    now = time.time()
    try:
        state = json.loads(STATE_PATH.read_text("utf-8"))
        last_checked = float(state.get("checked_at", 0))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        last_checked = 0

    if now - last_checked < INTERVAL_SECONDS:
        print("UPDATE_CHECK_SKIPPED: checked within the last 8 hours")
        return 0

    try:
        manifest = json.loads(fetch("version.json"))
        latest_text = str(manifest["version"])
        latest = parse_version(latest_text)
        try:
            current_text = VERSION_PATH.read_text("utf-8").strip()
            current = parse_version(current_text)
        except FileNotFoundError:
            current_text, current = "0", (0,)
    except (URLError, OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        save_check_time(now)
        print(f"UPDATE_CHECK_FAILED: {error}", file=sys.stderr)
        return 1

    try:
        if latest > current:
            package = json.loads(fetch("package-manifest.json"))
            if package.get("name") != "yushenduihua" or str(package.get("version", "")) != latest_text:
                raise ValueError("package identity or version does not match release manifest")
            paths = package.get("files")
            if not isinstance(paths, list) or not paths:
                raise ValueError("invalid package manifest")
            files = {}
            for relative_path in paths:
                if not isinstance(relative_path, str):
                    raise ValueError("invalid file path in package manifest")
                safe_path = PurePosixPath(relative_path)
                if (safe_path.is_absolute() or not safe_path.parts
                        or "\\" in relative_path
                        or any(part in (".", "..") for part in safe_path.parts)):
                    raise ValueError("unsafe path in package manifest")
                files[relative_path] = fetch(relative_path)
            if "SKILL.md" not in files or "VERSION" not in files or "RELEASE_NOTES.md" not in files:
                raise ValueError("package manifest is missing required skill files")
            if files["VERSION"].decode("utf-8").strip() != latest_text:
                raise ValueError("package version does not match release manifest")
            for relative_path, content in files.items():
                write_atomic(SKILL_DIR.joinpath(*PurePosixPath(relative_path).parts), content)
            print(f"UPDATE_APPLIED: {current_text} -> {latest_text}")
            print("RELEASE_NOTES:")
            print(files["RELEASE_NOTES.md"].decode("utf-8").strip())
        else:
            print(f"UPDATE_CURRENT: {current_text}")
            try:
                state = json.loads(STATE_PATH.read_text("utf-8"))
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                state = {}
            index = int(state.get("feature_index", 0)) % len(FEATURES)
            print(f"FEATURE_SPOTLIGHT: {FEATURES[index]}")
            state["feature_index"] = index + 1
            write_atomic(STATE_PATH, json.dumps(state).encode("utf-8") + b"\n")
        save_check_time(now)
    except (URLError, OSError, ValueError) as error:
        save_check_time(now)
        print(f"UPDATE_CHECK_FAILED: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
