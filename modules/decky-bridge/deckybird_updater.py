#!/usr/bin/env python3
"""
DeckyBird AppImage self-updater (checks, downloads, and installs from MosHub).

Only active when running directly as an AppImage downloaded from one of the
repositories — NEVER when installed as an RPM (e.g. ALT Linux) or via
Decky Loader Russia.
"""

import json
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.request

MOSHUB_RELEASES_API = "https://hub.mos.ru/api/v4/projects/Kowalski-coder%2FDeckyBird/releases"
STATE_SHM_PATH = "/dev/shm/deckybird_update_state.json"

_LOCK = threading.Lock()
_STATE = {
    "eligible": False,
    "reason": "",
    "checking": False,
    "available": False,
    "current_version": "",
    "latest_version": "",
    "download_url": "",
    "downloading": False,
    "progress": 0,
    "downloaded_bytes": 0,
    "total_bytes": 0,
    "installed": False,
    "restart_needed": False,
    "error": "",
    "last_checked": 0,
}


def get_current_version() -> str:
    ver = (os.environ.get("DECKYBIRD_VERSION") or "").strip()
    if ver:
        return ver
    script_dir = os.path.dirname(os.path.abspath(__file__))
    for cand in (
        os.path.join(script_dir, "..", "share", "deckybird", "VERSION"),
        os.path.join(script_dir, "..", "..", "Update", "DeckyBird", "VERSION"),
    ):
        try:
            if os.path.isfile(cand):
                with open(cand, "r", encoding="utf-8") as f:
                    v = f.read().strip()
                    if v:
                        return v
        except Exception:
            pass
    return "0.0.0.0"


def _parse_version(ver: str) -> tuple:
    nums = re.findall(r"\d+", ver or "")
    if not nums:
        return (0,)
    return tuple(int(n) for n in nums)


def check_eligibility() -> tuple:
    """Returns (eligible: bool, reason: str)."""
    if os.environ.get("DECKYBIRD_NO_SELFUPDATE") == "1":
        return False, "disabled_by_env"

    appimage = (os.environ.get("APPIMAGE") or "").strip()
    if not appimage:
        return False, "not_appimage"

    real_path = os.path.realpath(appimage)
    if not os.path.isfile(real_path):
        return False, "appimage_missing"

    if real_path.startswith(("/usr/", "/opt/")):
        return False, "system_package"

    # Skip if installed / managed via Decky Loader Russia
    home = os.path.expanduser("~")
    decky_markers = (
        os.path.join(home, ".local", "share", "applications", "deckybird.desktop"),
        os.path.join(home, ".local", "share", "deckybird", ".managed_by_decky"),
    )
    for m in decky_markers:
        if os.path.exists(m):
            return False, "managed_by_decky"

    lower_path = real_path.lower()
    if any(tok in lower_path for tok in ("deckyloader", "decky-apps", "homebrew/plugins")):
        return False, "managed_by_decky"

    parent_dir = os.path.dirname(real_path)
    if not os.access(parent_dir, os.W_OK):
        return False, "not_writable"

    return True, "appimage"


def _write_shm_state():
    try:
        with open(STATE_SHM_PATH + ".tmp", "w", encoding="utf-8") as f:
            json.dump(_STATE, f, ensure_ascii=False)
        os.replace(STATE_SHM_PATH + ".tmp", STATE_SHM_PATH)
    except Exception:
        pass


def get_status() -> dict:
    with _LOCK:
        return dict(_STATE)


def _send_notification(title: str, body: str):
    env = os.environ.copy()
    orig_ld = env.get("DECKYBIRD_ORIG_LD_LIBRARY_PATH")
    if orig_ld == "__UNSET__":
        env.pop("LD_LIBRARY_PATH", None)
    elif orig_ld is not None:
        env["LD_LIBRARY_PATH"] = orig_ld
    notify = shutil.which("notify-send")
    if notify:
        try:
            subprocess.Popen(
                [notify, "-a", "DeckyBird", "-i", "deckybird", title, body],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            pass


def init_updater():
    eligible, reason = check_eligibility()
    with _LOCK:
        _STATE["eligible"] = eligible
        _STATE["reason"] = reason
        _STATE["current_version"] = get_current_version()
        _write_shm_state()
    if eligible:
        t = threading.Thread(target=check_for_update, daemon=True)
        t.start()


def check_for_update() -> dict:
    eligible, reason = check_eligibility()
    cur_ver = get_current_version()
    with _LOCK:
        _STATE["eligible"] = eligible
        _STATE["reason"] = reason
        _STATE["current_version"] = cur_ver
        if not eligible:
            _STATE["available"] = False
            _STATE["checking"] = False
            _write_shm_state()
            return dict(_STATE)
        if _STATE["checking"]:
            return dict(_STATE)
        _STATE["checking"] = True
        _STATE["error"] = ""
        _write_shm_state()

    try:
        req = urllib.request.Request(
            MOSHUB_RELEASES_API,
            headers={"User-Agent": f"DeckyBird/{cur_ver}"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            releases = json.loads(resp.read().decode("utf-8"))

        best_ver = ""
        best_tuple = (0,)
        best_url = ""

        if isinstance(releases, list):
            for rel in releases:
                tag = str(rel.get("tag_name") or "").strip()
                if not tag:
                    continue
                t = _parse_version(tag)
                links = (rel.get("assets") or {}).get("links") or []
                asset_url = ""
                for lnk in links:
                    name = str(lnk.get("name") or "")
                    if name.endswith(".AppImage"):
                        asset_url = lnk.get("direct_asset_url") or lnk.get("url") or ""
                        break
                if asset_url and t > best_tuple:
                    best_tuple = t
                    best_ver = tag
                    best_url = asset_url

        cur_tuple = _parse_version(cur_ver)
        available = bool(best_url and best_tuple > cur_tuple)

        with _LOCK:
            _STATE["latest_version"] = best_ver
            _STATE["download_url"] = best_url if available else ""
            _STATE["available"] = available
            _STATE["last_checked"] = int(time.time())
            _STATE["checking"] = False
            _STATE["error"] = ""
            _write_shm_state()
    except Exception as ex:
        with _LOCK:
            _STATE["checking"] = False
            _STATE["error"] = str(ex)
            _STATE["last_checked"] = int(time.time())
            _write_shm_state()

    return get_status()


def _download_worker():
    with _LOCK:
        dl_url = _STATE.get("download_url") or ""
        target_ver = _STATE.get("latest_version") or ""
    appimage = os.path.realpath((os.environ.get("APPIMAGE") or "").strip())
    if not dl_url or not appimage or not os.path.isfile(appimage):
        with _LOCK:
            _STATE["downloading"] = False
            _STATE["error"] = "no_update_url"
            _write_shm_state()
        return

    tmp_path = os.path.join(
        os.path.dirname(appimage),
        f".{os.path.basename(appimage)}.update.{os.getpid()}",
    )
    try:
        req = urllib.request.Request(
            dl_url,
            headers={"User-Agent": f"DeckyBird/{get_current_version()}"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            total = int(resp.headers.get("Content-Length") or 0)
            with _LOCK:
                _STATE["total_bytes"] = total
                _STATE["downloaded_bytes"] = 0
                _STATE["progress"] = 0
                _write_shm_state()

            downloaded = 0
            last_write = 0.0
            with open(tmp_path, "wb") as out:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
                    downloaded += len(chunk)
                    pct = int((downloaded * 100) / total) if total > 0 else 0
                    if pct > 100:
                        pct = 100
                    now = time.time()
                    if now - last_write >= 0.15 or pct == 100:
                        last_write = now
                        with _LOCK:
                            _STATE["downloaded_bytes"] = downloaded
                            _STATE["progress"] = pct
                            _write_shm_state()

        # Basic validation: non-trivial size and ELF header
        if downloaded < 10 * 1024 * 1024:
            raise RuntimeError("Downloaded file is too small")
        with open(tmp_path, "rb") as chk:
            magic = chk.read(4)
            if magic != b"\x7fELF":
                raise RuntimeError("Downloaded file is not a valid AppImage binary")

        os.chmod(tmp_path, 0o755)
        os.replace(tmp_path, appimage)

        with _LOCK:
            _STATE["downloading"] = False
            _STATE["progress"] = 100
            _STATE["downloaded_bytes"] = downloaded
            _STATE["total_bytes"] = downloaded if total == 0 else total
            _STATE["installed"] = True
            _STATE["restart_needed"] = True
            _STATE["available"] = False
            _STATE["error"] = ""
            _write_shm_state()

        _send_notification(
            f"DeckyBird {target_ver}",
            "Обновление установлено. Изменения вступят в силу после перезапуска браузера.",
        )
    except Exception as ex:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass
        with _LOCK:
            _STATE["downloading"] = False
            _STATE["error"] = str(ex)
            _write_shm_state()


def start_update() -> dict:
    with _LOCK:
        if not _STATE.get("eligible"):
            return {"ok": False, "error": "not_eligible", "status": dict(_STATE)}
        if _STATE.get("installed"):
            return {"ok": True, "already_installed": True, "status": dict(_STATE)}
        if _STATE.get("downloading"):
            return {"ok": True, "already_downloading": True, "status": dict(_STATE)}
        if not _STATE.get("available") or not _STATE.get("download_url"):
            return {"ok": False, "error": "no_update_available", "status": dict(_STATE)}
        _STATE["downloading"] = True
        _STATE["progress"] = 0
        _STATE["downloaded_bytes"] = 0
        _STATE["error"] = ""
        _write_shm_state()

    t = threading.Thread(target=_download_worker, daemon=True)
    t.start()
    return {"ok": True, "status": get_status()}
