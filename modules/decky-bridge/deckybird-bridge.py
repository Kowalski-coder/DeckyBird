#!/usr/bin/env python3
"""
DeckyBird Bridge Daemon
1) Local HTTP control & UI server on 127.0.0.1:8406 (Mintsifry, WebApps UI/API, Extensions UI/API).
2) Selective HTTPS/HTTP proxy on 127.0.0.1:8405:
   - Dynamic per-host TLS MITM (signed by local bridge-ca.crt) for Extensions, Userscripts,
     Decentraleyes CDN cache, Privacy Badger, uBlock Origin, GhostPrint, and deckyloader.ru.
"""

import base64
import gzip
import http.client
import importlib.machinery
import importlib.util
import json
import mimetypes
import os
import re
import select
import socket
import ssl
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import deckybird_updater as updater
except Exception:
    updater = None

OSK_CMD_SHM_PATH = "/dev/shm/deckybird_osk_cmd"


def _write_osk_cmd(action: str) -> dict:
    try:
        ts_ms = int(time.time() * 1000)
        with open(OSK_CMD_SHM_PATH + ".tmp", "w", encoding="utf-8") as f:
            f.write(f"{action}:{ts_ms}\n")
        os.replace(OSK_CMD_SHM_PATH + ".tmp", OSK_CMD_SHM_PATH)
        return {"ok": True, "action": action}
    except Exception as ex:
        return {"ok": False, "error": str(ex)}


def _sync_controller_daemon(enabled: bool):
    """Start or stop deckybird-controller to match DeckyBird Input extension state."""
    if not enabled or os.environ.get("DECKYBIRD_NO_CONTROLLER") == "1":
        try:
            subprocess.run(["pkill", "-f", "decky.*-controller"], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        try:
            with open("/dev/shm/deckybird_ctrl_lmb", "wb") as f:
                f.write(b"0")
        except Exception:
            pass
        return

    # Check if already running
    try:
        res = subprocess.run(["pgrep", "-f", "decky.*-controller"], check=False,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode == 0:
            return
    except Exception:
        pass

    candidates = [
        os.environ.get("DECKYBIRD_CONTROLLER_BIN", ""),
        os.path.join(SCRIPT_DIR, "deckybird-controller"),
        os.path.join(SCRIPT_DIR, "..", "bin", "deckybird-controller"),
    ]
    ctrl_bin = next((c for c in candidates if c and os.path.isfile(c) and os.access(c, os.X_OK)), "")
    if ctrl_bin:
        try:
            subprocess.Popen([ctrl_bin], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
        except Exception:
            pass

PROXY_PORT = 8405
CONTROL_PORT = 8406
TORRENT_PORT = 8404
TARGET_HOSTS = {"deckyloader.ru", "www.deckyloader.ru"}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(os.path.expanduser("~"), ".local", "share", "deckybird")
MINCIFRY_FLAG = os.path.join(DATA_DIR, "mincifry_enabled")
BUNDLE_PATH = os.path.join(DATA_DIR, "cacert-bundle.pem")
CA_CERT = os.path.join(DATA_DIR, "bridge-ca.crt")
CA_KEY = os.path.join(DATA_DIR, "bridge-ca.key")
HOST_CERTS_DIR = os.path.join(DATA_DIR, "host-certs")
SHORTCUTS_PATH = os.path.join(DATA_DIR, "shortcuts.json")
SHORTCUTS_LAST_USED_PATH = os.path.join(DATA_DIR, "shortcuts_last_used.json")
SHORTCUT_ICONS_DIR = os.path.join(DATA_DIR, "shortcut_icons")
STEAM_AVATAR_PATH = os.path.join(DATA_DIR, "steam_avatar.jpg")
STEAM_PROFILE_PATH = os.path.join(DATA_DIR, "steam_profile.json")
_SHORTCUTS_LOCK = threading.Lock()
_TRANSLATE_COND = threading.Condition()
_TRANSLATE_SEQ = 0
_TRANSLATE_TARGET_URL = ""
TRANSLATE_CONFIG_PATH = os.path.join(DATA_DIR, "translate_config.json")


def _load_translate_config() -> dict:
    if os.path.isfile(TRANSLATE_CONFIG_PATH):
        try:
            with open(TRANSLATE_CONFIG_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict):
                return {"target_lang": str(d.get("target_lang") or "auto")}
        except Exception:
            pass
    return {"target_lang": "auto"}


def _save_translate_config(cfg: dict):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(TRANSLATE_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)


def _resolve_translate_lang(req_tl: str = "auto") -> str:
    tl = (req_tl or "auto").strip()
    if tl == "auto":
        tl = (_load_translate_config().get("target_lang") or "auto").strip()
    if tl == "auto":
        tl = (get_i18n_dict().get("lang") or "en").strip()
    if tl == "es-419":
        tl = "es"
    elif tl == "pt-BR":
        tl = "pt"
    return tl


_DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _translate_batch(texts: list, tl: str) -> list:
    if not texts:
        return []
    pairs = [("client", "dict-chrome-ex"), ("sl", "auto"), ("tl", tl)]
    url = f"https://clients5.google.com/translate_a/t?{urllib.parse.urlencode(pairs)}"
    body = urllib.parse.urlencode([("q", t) for t in texts]).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        },
        method="POST",
    )
    try:
        with _DIRECT_OPENER.open(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        if isinstance(data, list):
            out = []
            for i, item in enumerate(data):
                if isinstance(item, list) and item and isinstance(item[0], str):
                    out.append(item[0])
                elif isinstance(item, str):
                    out.append(item)
                else:
                    out.append(texts[i] if i < len(texts) else "")
            if len(out) == len(texts):
                return out
    except Exception:
        pass
    return texts

for _p in (
    os.path.join(SCRIPT_DIR, "..", "webapps"),
    os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "webapps"),
    os.path.join(SCRIPT_DIR, "..", "extensions"),
    os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "extensions"),
):
    _ap = os.path.abspath(_p)
    if os.path.isdir(_ap) and _ap not in sys.path:
        sys.path.insert(0, _ap)

import deckybird_webapp_manager as webapp_mgr
import ext_manager as ext_mgr


def _load_torrent_svc():
    for cand in (
        os.path.join(SCRIPT_DIR, "deckybird-torrent-service"),
        os.path.join(SCRIPT_DIR, "..", "torrent", "deckybird-torrent-service"),
    ):
        p = os.path.abspath(cand)
        if os.path.isfile(p):
            loader = importlib.machinery.SourceFileLoader("deckybird_torrent_svc", p)
            spec = importlib.util.spec_from_loader("deckybird_torrent_svc", loader)
            mod = importlib.util.module_from_spec(spec)
            loader.exec_module(mod)
            return mod
    return None


torrent_svc = _load_torrent_svc()

BUILTIN_SEARCH_ENGINES = {
    "Bing": "https://www.bing.com/search?q=%s",
    "Brave": "https://search.brave.com/search?q=%s",
    "DuckDuckGo": "https://duckduckgo.com/?q=%s",
    "Ecosia": "https://ecosia.org/search?q=%s",
    "Google": "https://www.google.com/search?q=%s",
    "Kagi": "https://kagi.com/search?q=%s",
    "Mojeek": "https://www.mojeek.com/search?q=%s",
    "Qwant": "https://www.qwant.com/?q=%s&t=web",
    "Startpage": "https://startpage.com/search?q=%s",
    "Yahoo": "https://search.yahoo.com/search?p=%s",
    "Yandex": "https://yandex.com/search/?text=%s",
}


def load_ladybird_settings():
    cfg_root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    candidates = [
        os.path.join(cfg_root, "Ladybird", "Profiles", "default", "Settings.json"),
        os.path.join(cfg_root, "Ladybird", "Settings.json"),
    ]
    settings_path = next((p for p in candidates if os.path.isfile(p)), "")
    if not settings_path:
        return {}
    try:
        with open(settings_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def get_active_search_engine():
    default_name = "DuckDuckGo"
    default_url = BUILTIN_SEARCH_ENGINES[default_name]
    data = load_ladybird_settings()
    se = data.get("searchEngine") or {}
    name = se.get("engine")
    engines = [{"name": k, "url": v} for k, v in BUILTIN_SEARCH_ENGINES.items()]
    for custom in se.get("custom") or []:
        if isinstance(custom, dict) and custom.get("name") and custom.get("url"):
            engines.append({"name": custom["name"], "url": custom["url"]})
    if not name:
        return {"ok": True, "name": default_name, "url": default_url, "engines": engines}
    if name in BUILTIN_SEARCH_ENGINES:
        return {"ok": True, "name": name, "url": BUILTIN_SEARCH_ENGINES[name], "engines": engines}
    for custom in se.get("custom") or []:
        if isinstance(custom, dict) and custom.get("name") == name and custom.get("url"):
            return {"ok": True, "name": name, "url": custom["url"], "engines": engines}
    return {"ok": True, "name": default_name, "url": default_url, "engines": engines}


def open_steam_keyboard():
    env = os.environ.copy()
    for var, orig_var in (
        ("LD_LIBRARY_PATH", "DECKYBIRD_ORIG_LD_LIBRARY_PATH"),
        ("PATH", "DECKYBIRD_ORIG_PATH"),
        ("QT_PLUGIN_PATH", "DECKYBIRD_ORIG_QT_PLUGIN_PATH"),
        ("XDG_DATA_DIRS", "DECKYBIRD_ORIG_XDG_DATA_DIRS"),
        ("LD_PRELOAD", "DECKYBIRD_ORIG_LD_PRELOAD"),
    ):
        orig = env.get(orig_var)
        if orig == "__UNSET__":
            env.pop(var, None)
        elif orig is not None:
            env[var] = orig
    try:
        subprocess.Popen(
            ["/usr/bin/steam", "-ifrunning", "steam://open/keyboard"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return {"ok": True}
    except Exception as ex:
        return {"ok": False, "error": str(ex)}


def set_active_search_engine(engine_name: str):
    cfg_root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    candidates = [
        os.path.join(cfg_root, "Ladybird", "Profiles", "default", "Settings.json"),
        os.path.join(cfg_root, "Ladybird", "Settings.json"),
    ]
    settings_path = next((p for p in candidates if os.path.isfile(p)), candidates[0])
    os.makedirs(os.path.dirname(settings_path), exist_ok=True)
    try:
        with open(settings_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {}
    data.setdefault("searchEngine", {})["engine"] = engine_name
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return get_active_search_engine()


def get_system_status():
    net_type = "offline"
    wifi_signal = None
    try:
        for iface in os.listdir("/sys/class/net"):
            if iface == "lo":
                continue
            state_path = f"/sys/class/net/{iface}/operstate"
            if not os.path.isfile(state_path):
                continue
            with open(state_path, "r", encoding="utf-8", errors="ignore") as f:
                if f.read().strip() != "up":
                    continue
            if os.path.isdir(f"/sys/class/net/{iface}/wireless"):
                net_type = "wifi"
                if os.path.isfile("/proc/net/wireless"):
                    with open("/proc/net/wireless", "r", encoding="utf-8", errors="ignore") as wf:
                        for line in wf:
                            if line.strip().startswith(iface + ":"):
                                parts = line.split()
                                if len(parts) >= 3:
                                    try:
                                        qual = float(parts[2].rstrip("."))
                                        wifi_signal = max(0, min(100, int(round(qual * 100.0 / 70.0))))
                                    except Exception:
                                        pass
                break
            else:
                net_type = "ethernet"
    except Exception:
        pass

    battery = None
    try:
        for entry in sorted(os.listdir("/sys/class/power_supply")):
            if not entry.startswith("BAT"):
                continue
            cap_p = f"/sys/class/power_supply/{entry}/capacity"
            st_p = f"/sys/class/power_supply/{entry}/status"
            if os.path.isfile(cap_p):
                with open(cap_p, "r", encoding="utf-8", errors="ignore") as f:
                    cap = int(f.read().strip())
                st = "Unknown"
                if os.path.isfile(st_p):
                    with open(st_p, "r", encoding="utf-8", errors="ignore") as f:
                        st = f.read().strip()
                battery = {"capacity": cap, "charging": st.lower() in ("charging", "full")}
                break
    except Exception:
        pass

    return {
        "ok": True,
        "time": time.strftime("%H:%M"),
        "network": {"type": net_type, "signal": wifi_signal},
        "battery": battery,
        "steam_installed": webapp_mgr.is_steam_installed(),
    }


def _normalize_shortcut_url(raw_url: str) -> str:
    u = (raw_url or "").strip()
    if not u:
        return ""
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", u):
        u = "https://" + u
    return u


def _load_custom_shortcuts():
    with _SHORTCUTS_LOCK:
        if not os.path.isfile(SHORTCUTS_PATH):
            return []
        try:
            with open(SHORTCUTS_PATH, "r", encoding="utf-8") as f:
                items = json.load(f)
            return items if isinstance(items, list) else []
        except Exception:
            return []


def _save_custom_shortcuts(items):
    os.makedirs(DATA_DIR, exist_ok=True)
    with _SHORTCUTS_LOCK:
        with open(SHORTCUTS_PATH, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)


def _load_shortcuts_last_used():
    with _SHORTCUTS_LOCK:
        if not os.path.isfile(SHORTCUTS_LAST_USED_PATH):
            return {}
        try:
            with open(SHORTCUTS_LAST_USED_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return {}
            out = {}
            for k, v in data.items():
                if isinstance(k, str) and isinstance(v, (int, float)):
                    out[k] = int(v)
            return out
        except Exception:
            return {}


def _save_shortcuts_last_used(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    with _SHORTCUTS_LOCK:
        with open(SHORTCUTS_LAST_USED_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


def record_shortcut_launch(sc_id: str, ts=None):
    sc_id = (sc_id or "").strip()
    if not sc_id:
        return {"ok": False, "error": "invalid_id"}
    now_ms = int(time.time() * 1000)
    if isinstance(ts, (int, float)) and ts > 0:
        stamp = min(int(ts), now_ms + 60000)
    else:
        stamp = now_ms
    data = _load_shortcuts_last_used()
    data[sc_id] = max(int(data.get(sc_id, 0)), stamp)
    _save_shortcuts_last_used(data)
    return {"ok": True, "id": sc_id, "last_used": data[sc_id]}


def _download_bytes(url: str, timeout: int = 8) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) DeckyBird/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(2 * 1024 * 1024)


def add_custom_shortcut(name: str, url: str):
    norm_url = _normalize_shortcut_url(url)
    parsed = urllib.parse.urlparse(norm_url)
    host = (parsed.hostname or "").lower()
    if not norm_url or not host:
        return {"ok": False, "error": "invalid_url"}
    title = (name or "").strip() or host
    sc_id = f"sc_{int(time.time() * 1000)}_{os.getpid()}"
    item = {
        "id": sc_id,
        "name": title,
        "url": norm_url,
        "host": host,
        "has_icon": False,
    }
    items = _load_custom_shortcuts()
    items.append(item)
    _save_custom_shortcuts(items)

    def _fetch_icon_bg():
        try:
            icon_bytes = webapp_mgr.fetch_favicon_bytes(norm_url)
            if icon_bytes:
                os.makedirs(SHORTCUT_ICONS_DIR, exist_ok=True)
                with open(os.path.join(SHORTCUT_ICONS_DIR, f"{sc_id}.png"), "wb") as f:
                    f.write(icon_bytes)
                cur = _load_custom_shortcuts()
                for it in cur:
                    if it.get("id") == sc_id:
                        it["has_icon"] = True
                        break
                _save_custom_shortcuts(cur)
        except Exception:
            pass

    threading.Thread(target=_fetch_icon_bg, daemon=True).start()
    return {"ok": True, "item": item}


def delete_custom_shortcut(sc_id: str):
    items = _load_custom_shortcuts()
    new_items = [x for x in items if x.get("id") != sc_id]
    _save_custom_shortcuts(new_items)
    last_used = _load_shortcuts_last_used()
    if sc_id in last_used:
        last_used.pop(sc_id, None)
        _save_shortcuts_last_used(last_used)
    icon_p = os.path.join(SHORTCUT_ICONS_DIR, f"{re.sub(r'[^a-zA-Z0-9_-]', '', sc_id)}.png")
    if os.path.isfile(icon_p):
        try:
            os.remove(icon_p)
        except Exception:
            pass
    return {"ok": True}


def maybe_capture_steam_avatar(host: str, html: str):
    hl = (host or "").lower()
    if hl not in ("store.steampowered.com", "steamcommunity.com"):
        return
    m = re.search(
        r'class="[^"]*\buser_avatar\b[^"]*"[^>]*>.*?<img[^>]+src="([^"]+avatars[^"]+)"',
        html,
        re.IGNORECASE | re.DOTALL,
    )
    if not m:
        m = re.search(
            r'class="[^"]*\bplayerAvatar\b[^"]*"[^>]*>.*?<img[^>]+src="(https://avatars\.[^"]+)"',
            html,
            re.IGNORECASE | re.DOTALL,
        )
    if not m:
        return
    avatar_url = m.group(1).replace("&amp;", "&")

    def _worker():
        try:
            if os.path.isfile(STEAM_PROFILE_PATH):
                with open(STEAM_PROFILE_PATH, "r", encoding="utf-8") as f:
                    prev = json.load(f)
                if prev.get("avatar_url") == avatar_url and os.path.isfile(STEAM_AVATAR_PATH):
                    return
            data = _download_bytes(avatar_url, timeout=10)
            if data:
                os.makedirs(DATA_DIR, exist_ok=True)
                with open(STEAM_AVATAR_PATH, "wb") as f:
                    f.write(data)
                with open(STEAM_PROFILE_PATH, "w", encoding="utf-8") as f:
                    json.dump({"avatar_url": avatar_url, "updated_at": int(time.time())}, f)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def maybe_capture_shortcut_icon(host: str, full_url: str, html: str):
    hl = (host or "").lower()
    hl_bare = hl[4:] if hl.startswith("www.") else hl
    items = _load_custom_shortcuts()
    targets = [
        it for it in items
        if not it.get("has_icon") and (
            it.get("host") == hl or (it.get("host", "").removeprefix("www.") == hl_bare)
        )
    ]
    if not targets:
        return

    icon_href = ""
    for pat in (
        r'<link[^>]+rel=["\'](?:apple-touch-icon|icon|shortcut icon)["\'][^>]+href=["\']([^"\']+)["\']',
        r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\'](?:apple-touch-icon|icon|shortcut icon)["\']',
    ):
        m = re.search(pat, html, re.IGNORECASE)
        if m:
            icon_href = m.group(1).strip()
            break
    icon_url = urllib.parse.urljoin(full_url, icon_href) if icon_href else f"https://{host}/favicon.ico"

    def _worker():
        try:
            data = _download_bytes(icon_url, timeout=8)
            if not data:
                data = webapp_mgr.fetch_favicon_bytes(full_url)
            if not data:
                return
            os.makedirs(SHORTCUT_ICONS_DIR, exist_ok=True)
            cur_items = _load_custom_shortcuts()
            changed = False
            for it in cur_items:
                if any(t.get("id") == it.get("id") for t in targets):
                    with open(os.path.join(SHORTCUT_ICONS_DIR, f"{it['id']}.png"), "wb") as f:
                        f.write(data)
                    it["has_icon"] = True
                    changed = True
            if changed:
                _save_custom_shortcuts(cur_items)
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


def get_appearance_settings():
    data = load_ladybird_settings()
    app = data.get("appearance") or {}
    return {
        "ok": True,
        "interfaceTheme": app.get("interfaceTheme") or "dark",
        "colorTheme": app.get("colorTheme") or "harbor",
    }


def find_certs_dir():
    for candidate in (
        os.environ.get("DECKYBIRD_CERTS_DIR", ""),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "certs"),
        os.path.join(SCRIPT_DIR, "..", "certs"),
    ):
        if candidate and os.path.isdir(candidate):
            return candidate
    return ""


def find_page_script():
    for candidate in (
        os.path.join(SCRIPT_DIR, "decky_page_script.js"),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "decky_page_script.js"),
    ):
        if os.path.isfile(candidate):
            with open(candidate, "r", encoding="utf-8") as f:
                return f.read()
    return ""


def find_sound_file(filename: str) -> str:
    safe_name = os.path.basename(filename or "")
    if not safe_name.endswith(".wav"):
        return ""
    for base in (
        os.path.join(SCRIPT_DIR, "..", "share", "Lagom", "ladybird", "about-pages", "sounds"),
        os.path.join(SCRIPT_DIR, "..", "startpage", "sounds"),
    ):
        p = os.path.join(os.path.abspath(base), safe_name)
        if os.path.isfile(p):
            return p
    return ""


def find_i18n_dir():
    for cand in (
        os.environ.get("DECKYBIRD_I18N_DIR", ""),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "i18n"),
        os.path.join(SCRIPT_DIR, "..", "i18n", "langs"),
    ):
        if cand and os.path.isdir(cand):
            return os.path.abspath(cand)
    return ""


LANG_FILE = os.path.expanduser("~/.local/share/deckybird/lang")


def get_i18n_dict():
    steam_ok = webapp_mgr.is_steam_installed()
    lang = os.environ.get("DECKYBIRD_LANG") or "en"
    if not steam_ok and os.path.isfile(LANG_FILE):
        try:
            with open(LANG_FILE, "r", encoding="utf-8") as f:
                saved = f.read().strip()
            if saved:
                lang = saved
        except Exception:
            pass
    i18n_dir = find_i18n_dir()
    if i18n_dir:
        for code in (lang, lang.split("-")[0]):
            p = os.path.join(i18n_dir, f"{code}.json")
            if os.path.isfile(p):
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        return {"ok": True, "lang": lang, "steam_installed": steam_ok, "dict": json.load(f)}
                except Exception:
                    pass
    return {"ok": True, "lang": lang, "steam_installed": steam_ok, "dict": {"About Ladybird": "About DeckyBird"}}


def set_manual_lang(code: str):
    if webapp_mgr.is_steam_installed():
        return {"ok": False, "error": "steam_installed"}
    code = re.sub(r"[^a-zA-Z0-9_-]", "", (code or "").strip())
    i18n_dir = find_i18n_dir()
    if not code or not i18n_dir or not os.path.isfile(os.path.join(i18n_dir, f"{code}.json")):
        return {"ok": False, "error": "invalid_lang"}
    os.makedirs(os.path.dirname(LANG_FILE), exist_ok=True)
    with open(LANG_FILE, "w", encoding="utf-8") as f:
        f.write(code)
    os.environ["DECKYBIRD_LANG"] = code
    return get_i18n_dict()


def find_ui_file(subpath: str) -> str:
    for base in (
        os.path.join(SCRIPT_DIR, "..", "webapps", "ui"),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "webapps", "ui"),
        os.path.join(SCRIPT_DIR, "..", "extensions", "ui"),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "extensions", "ui"),
    ):
        p = os.path.join(os.path.abspath(base), subpath)
        if os.path.isfile(p):
            return p
    return ""


def is_mincifry_enabled():
    if not os.path.isfile(MINCIFRY_FLAG):
        return True
    try:
        with open(MINCIFRY_FLAG, "r", encoding="utf-8") as f:
            return f.read().strip() != "0"
    except Exception:
        return True


def is_decky_loader_installed():
    for d in (os.path.expanduser("~/homebrew"), "/home/deck/homebrew"):
        if os.path.isdir(d):
            return True
    return False


def get_torrent_plugin_status():
    if not is_decky_loader_installed() or not torrent_svc:
        return {"plugin_installed": False, "plugin_update_available": False}
    hb_dir = torrent_svc.get_homebrew_dir()
    bird_dir = torrent_svc.find_plugin_on_disk(hb_dir, "TorrentBird")
    legacy_dir = torrent_svc.find_plugin_on_disk(hb_dir, "TorrentWolf") or torrent_svc.find_plugin_on_disk(hb_dir, "DeckTorrent")
    installed_ver = ""
    if bird_dir:
        pkg_p = os.path.join(bird_dir, "package.json")
        if os.path.isfile(pkg_p):
            try:
                with open(pkg_p, "r", encoding="utf-8") as f:
                    installed_ver = json.load(f).get("version", "")
            except Exception:
                pass
    return {
        "plugin_installed": bool(bird_dir or legacy_dir),
        "plugin_update_available": bool(legacy_dir or (bird_dir and installed_ver != "2.2.0")),
    }


def install_or_update_torrentbird():
    if not torrent_svc:
        return {"ok": False, "error": "torrent_svc_unavailable"}
    try:
        torrent_svc._ensure_transmission_running()
        torrent_svc.decky_uninstall_plugin("TorrentWolf")
        torrent_svc.decky_uninstall_plugin("DeckTorrent")
        hb_dir = torrent_svc.get_homebrew_dir()
        import shutil
        for leg in ("TorrentWolf", "DeckTorrent"):
            lp = os.path.join(hb_dir, "plugins", leg)
            if os.path.isdir(lp) and os.access(lp, os.W_OK):
                try:
                    shutil.rmtree(lp)
                except Exception:
                    pass
        torrent_svc.ensure_torrentbird_zip()
        if torrent_svc.get_decky_token():
            res = torrent_svc.decky_install_plugin(
                f"http://127.0.0.1:{CONTROL_PORT}/plugins/TorrentBird.zip",
                "TorrentBird",
                "2.2.0",
                "",
                timeout=30,
            )
            if res.get("ok"):
                return {"ok": True, "installed": True}
            return {"ok": False, "error": res.get("error", "Установка плагина не удалась")}
        dest_plugin = os.path.join(hb_dir, "plugins", "TorrentBird")
        src_plugin = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "share", "deckywolf", "plugins", "TorrentBird"))
        if not os.path.isdir(src_plugin):
            src_plugin = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "torrent", "plugins", "TorrentBird"))
        if os.path.isdir(src_plugin):
            if not os.access(os.path.join(hb_dir, "plugins"), os.W_OK):
                return {"ok": False, "error": "Служба Decky Loader не активна"}
            if os.path.isdir(dest_plugin):
                shutil.rmtree(dest_plugin)
            shutil.copytree(src_plugin, dest_plugin)
        return {"ok": True, "installed": True}
    except Exception as ex:
        return {"ok": False, "error": str(ex)}


def rebuild_ca_bundle():
    os.makedirs(DATA_DIR, exist_ok=True)
    sys_ca = ""
    for c in ("/etc/ssl/certs/ca-certificates.crt", "/etc/ssl/cert.pem", "/etc/pki/tls/certs/ca-bundle.crt"):
        if os.path.isfile(c):
            sys_ca = c
            break
    if not sys_ca:
        return False

    parts = []
    with open(sys_ca, "r", encoding="utf-8", errors="ignore") as f:
        parts.append(f.read())

    if os.path.isfile(CA_CERT):
        with open(CA_CERT, "r", encoding="utf-8", errors="ignore") as f:
            parts.append("\n" + f.read())

    if is_mincifry_enabled():
        cdir = find_certs_dir()
        if cdir:
            for name in sorted(os.listdir(cdir)):
                if name.endswith(".crt") or name.endswith(".pem"):
                    with open(os.path.join(cdir, name), "r", encoding="utf-8", errors="ignore") as f:
                        parts.append("\n" + f.read())

    tmp_path = BUNDLE_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write("".join(parts))
    os.replace(tmp_path, BUNDLE_PATH)
    return True


def ensure_bridge_certs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(HOST_CERTS_DIR, exist_ok=True)
    if not (os.path.isfile(CA_CERT) and os.path.isfile(CA_KEY)):
        subprocess.run(
            [
                "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                "-keyout", CA_KEY, "-out", CA_CERT,
                "-days", "3650", "-subj", "/CN=DeckyBird Local Bridge CA",
                "-addext", "basicConstraints=critical,CA:TRUE",
                "-addext", "keyUsage=critical,keyCertSign,cRLSign",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


_CERT_LOCK = threading.Lock()
_SSL_CTX_CACHE = {}


def get_host_ssl_context(host: str) -> ssl.SSLContext:
    host_clean = re.sub(r"[^a-zA-Z0-9._-]", "_", (host or "localhost").lower())
    with _CERT_LOCK:
        if host_clean in _SSL_CTX_CACHE:
            return _SSL_CTX_CACHE[host_clean]

        crt_path = os.path.join(HOST_CERTS_DIR, f"{host_clean}.crt")
        key_path = os.path.join(HOST_CERTS_DIR, f"{host_clean}.key")
        if not (os.path.isfile(crt_path) and os.path.isfile(key_path)):
            csr_path = os.path.join(HOST_CERTS_DIR, f"{host_clean}.csr")
            ext_path = os.path.join(HOST_CERTS_DIR, f"{host_clean}.ext")
            is_ip = bool(re.fullmatch(r"\d+\.\d+\.\d+\.\d+", host or ""))
            san_line = f"subjectAltName=IP:{host}\n" if is_ip else f"subjectAltName=DNS:{host},DNS:*.{host}\n"
            with open(ext_path, "w", encoding="utf-8") as f:
                f.write(
                    "authorityKeyIdentifier=keyid,issuer\n"
                    "basicConstraints=CA:FALSE\n"
                    "keyUsage=digitalSignature,keyEncipherment\n"
                    "extendedKeyUsage=serverAuth\n"
                    + san_line
                )
            subprocess.run(
                [
                    "openssl", "req", "-new", "-newkey", "rsa:2048", "-nodes",
                    "-keyout", key_path, "-out", csr_path,
                    "-subj", f"/CN={host[:60]}",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            subprocess.run(
                [
                    "openssl", "x509", "-req", "-in", csr_path,
                    "-CA", CA_CERT, "-CAkey", CA_KEY, "-CAcreateserial",
                    "-out", crt_path, "-days", "825", "-extfile", ext_path,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            for p in (csr_path, ext_path):
                if os.path.exists(p):
                    os.remove(p)

        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(certfile=crt_path, keyfile=key_path)
        _SSL_CTX_CACHE[host_clean] = ctx
        return ctx


class ControlHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def _send_bytes(self, code, ctype, data: bytes):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send_json(204, {})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/mincifry/status":
            self._send_json(200, {"ok": True, "enabled": is_mincifry_enabled()})
        elif path == "/api/decky/status":
            st = {"ok": True, "installed": is_decky_loader_installed()}
            st.update(get_torrent_plugin_status())
            self._send_json(200, st)
        elif path == "/plugins/TorrentBird.zip":
            zp = torrent_svc.ensure_torrentbird_zip() if torrent_svc else None
            if zp and os.path.isfile(zp):
                with open(zp, "rb") as f:
                    self._send_bytes(200, "application/zip", f.read())
            else:
                self._send_bytes(404, "text/plain", b"")
        elif path == "/api/system/keyboard":
            self._send_json(200, open_steam_keyboard())
        elif path == "/api/version":
            ver = updater.get_current_version() if updater else (os.environ.get("DECKYBIRD_VERSION") or "0.0.0.0")
            self._send_json(200, {"ok": True, "version": ver})
        elif path == "/api/update/status":
            if updater:
                self._send_json(200, {"ok": True, **updater.get_status()})
            else:
                self._send_json(200, {"ok": True, "eligible": False, "available": False, "current_version": os.environ.get("DECKYBIRD_VERSION") or "0.0.0.0"})
        elif path == "/api/search-engine":
            self._send_json(200, get_active_search_engine())
        elif path == "/api/appearance":
            self._send_json(200, get_appearance_settings())
        elif path == "/api/i18n/dict":
            self._send_json(200, get_i18n_dict())
        elif path == "/api/system/status":
            self._send_json(200, get_system_status())
        elif path == "/api/steam/status":
            self._send_json(200, {"ok": True, "has_avatar": os.path.isfile(STEAM_AVATAR_PATH)})
        elif path == "/api/steam/avatar":
            if os.path.isfile(STEAM_AVATAR_PATH):
                with open(STEAM_AVATAR_PATH, "rb") as f:
                    self._send_bytes(200, "image/jpeg", f.read())
            else:
                self._send_bytes(404, "text/plain", b"")
        elif path == "/api/shortcuts":
            self._send_json(200, {
                "ok": True,
                "items": _load_custom_shortcuts(),
                "last_used": _load_shortcuts_last_used(),
            })
        elif path == "/api/shortcuts/icon":
            sc_id = re.sub(r"[^a-zA-Z0-9_-]", "", (qs.get("id") or [""])[0])
            icon_p = os.path.join(SHORTCUT_ICONS_DIR, f"{sc_id}.png")
            if sc_id and os.path.isfile(icon_p):
                with open(icon_p, "rb") as f:
                    self._send_bytes(200, "image/png", f.read())
            else:
                self._send_bytes(404, "text/plain", b"")
        elif path == "/api/ext/translate_config":
            self._send_json(200, {"ok": True, **_load_translate_config()})
        elif path == "/api/ext/translate_wait":
            try:
                client_seq = int((qs.get("seq") or ["0"])[0])
            except Exception:
                client_seq = 0
            page_url = (qs.get("url") or [""])[0].strip()
            with _TRANSLATE_COND:
                if _TRANSLATE_SEQ <= client_seq:
                    _TRANSLATE_COND.wait(timeout=20.0)
                cur_seq = _TRANSLATE_SEQ
                trg_url = _TRANSLATE_TARGET_URL
            should_tr = False
            if cur_seq > client_seq:
                if not trg_url or not page_url:
                    should_tr = True
                else:
                    p_req = urllib.parse.urlparse(page_url)
                    t_norm = trg_url if "://" in trg_url else ("https://" + trg_url)
                    p_trg = urllib.parse.urlparse(t_norm)
                    h_req = (p_req.hostname or "").lower()
                    h_trg = (p_trg.hostname or "").lower()
                    if not h_trg or h_req == h_trg or ext_mgr._base_domain(h_req) == ext_mgr._base_domain(h_trg):
                        should_tr = True
            tl = _resolve_translate_lang("auto") if should_tr else "auto"
            self._send_json(200, {"ok": True, "translate": should_tr, "seq": cur_seq, "tl": tl})
        elif path == "/api/ext/translate":
            target_url = (qs.get("url") or [""])[0].strip()
            if not target_url:
                self._send_json(400, {"ok": False, "error": "invalid_url"})
                return
            if "://" not in target_url:
                target_url = "https://" + target_url
            if not (target_url.startswith("http://") or target_url.startswith("https://")):
                self._send_json(400, {"ok": False, "error": "invalid_url"})
                return
            st = ext_mgr.load_state()
            gt = st.get("builtins", {}).get("google-translate", {})
            tl = (gt.get("target_lang") or "auto").strip()
            if tl == "auto":
                tl = (get_i18n_dict().get("lang") or "en").strip()
            if tl in ("es-419",):
                tl = "es"
            elif tl in ("pt-BR",):
                tl = "pt"
            dest = f"https://translate.google.com/translate?sl=auto&tl={urllib.parse.quote(tl, safe='')}&u={urllib.parse.quote(target_url, safe='')}"
            self.send_response(302)
            self.send_header("Location", dest)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
        elif path == "/webapps":
            p = find_ui_file("webapps.html")
            if p:
                with open(p, "rb") as f:
                    self._send_bytes(200, "text/html; charset=utf-8", f.read())
            else:
                self._send_json(404, {"ok": False, "error": "webapps_ui_missing"})
        elif path == "/extensions":
            p = find_ui_file("extensions.html")
            if p:
                with open(p, "rb") as f:
                    self._send_bytes(200, "text/html; charset=utf-8", f.read())
            else:
                self._send_json(404, {"ok": False, "error": "extensions_ui_missing"})
        elif path.startswith("/sounds/"):
            p = find_sound_file(path[len("/sounds/"):])
            if p:
                with open(p, "rb") as f:
                    self._send_bytes(200, "audio/wav", f.read())
            else:
                self._send_bytes(404, "text/plain", b"")
        elif path.startswith("/ext-res/"):
            rel = path[len("/ext-res/"):]
            ext_id, _, inner = rel.partition("/")
            safe_id = re.sub(r"[^a-zA-Z0-9_-]", "", ext_id)
            target = os.path.abspath(os.path.join(ext_mgr.EXT_DIR, safe_id, inner))
            ext_root = os.path.abspath(os.path.join(ext_mgr.EXT_DIR, safe_id))
            if target.startswith(ext_root) and os.path.isfile(target):
                ctype, _ = mimetypes.guess_type(target)
                with open(target, "rb") as f:
                    raw = f.read()
                self._send_bytes(200, ctype or "application/octet-stream", raw)
            else:
                self._send_json(404, {"ok": False, "error": "not_found"})
        elif path == "/api/webapps/list":
            self._send_json(200, {"ok": True, "items": webapp_mgr.list_webapps()})
        elif path == "/api/webapps/favicon":
            domain = (qs.get("domain") or [""])[0]
            try:
                data = webapp_mgr.fetch_favicon_bytes("https://" + domain)
                if data:
                    self._send_bytes(200, "image/png", data)
                    return
            except Exception:
                pass
            self._send_bytes(404, "text/plain", b"")
        elif path == "/api/ext/state":
            self._send_json(200, ext_mgr.load_state())
        elif path == "/api/ext/storage":
            ext_id = (qs.get("ext") or ["default"])[0]
            area = (qs.get("area") or ["local"])[0]
            self._send_json(200, ext_mgr.handle_storage_api(ext_id, area))
        else:
            self._send_json(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/mincifry/toggle":
            new_state = not is_mincifry_enabled()
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(MINCIFRY_FLAG, "w", encoding="utf-8") as f:
                f.write("1" if new_state else "0")
            rebuild_ca_bundle()
            self._send_json(200, {"ok": True, "enabled": new_state, "restartRequired": True})
        elif path == "/api/decky/update-torrentbird":
            res = install_or_update_torrentbird()
            self._send_json(200 if res.get("ok") else 500, res)
        elif path == "/api/system/keyboard":
            self._send_json(200, open_steam_keyboard())
        elif path == "/api/osk/show":
            self._send_json(200, _write_osk_cmd("show"))
        elif path == "/api/osk/hide":
            self._send_json(200, _write_osk_cmd("hide"))
        elif path == "/api/update/check":
            if updater:
                self._send_json(200, {"ok": True, **updater.check_for_update()})
            else:
                self._send_json(200, {"ok": False, "eligible": False})
        elif path == "/api/update/start":
            if updater:
                res = updater.start_update()
                self._send_json(200 if res.get("ok") else 400, res)
            else:
                self._send_json(400, {"ok": False, "error": "updater_unavailable"})
        elif path == "/api/search-engine":
            body = self._read_json_body()
            self._send_json(200, set_active_search_engine(body.get("engine", "")))
        elif path == "/api/i18n/lang":
            body = self._read_json_body()
            res = set_manual_lang(body.get("lang", ""))
            self._send_json(200 if res.get("ok") else 400, res)
        elif path == "/api/shortcuts/add":
            body = self._read_json_body()
            self._send_json(200, add_custom_shortcut(body.get("name", ""), body.get("url", "")))
        elif path == "/api/shortcuts/delete":
            body = self._read_json_body()
            self._send_json(200, delete_custom_shortcut(body.get("id", "")))
        elif path == "/api/shortcuts/launch":
            body = self._read_json_body()
            self._send_json(200, record_shortcut_launch(body.get("id", ""), body.get("ts")))
        elif path == "/api/webapps/create":
            body = self._read_json_body()
            res = webapp_mgr.create_webapp(
                name=body.get("name"),
                url=body.get("url"),
                icon_b64=body.get("icon_b64"),
            )
            self._send_json(200, res)
        elif path == "/api/webapps/launch":
            body = self._read_json_body()
            self._send_json(200, webapp_mgr.launch_webapp(body.get("id", "")))
        elif path == "/api/webapps/delete":
            body = self._read_json_body()
            self._send_json(200, webapp_mgr.delete_webapp(body.get("id", "")))
        elif path == "/api/ext/translate_trigger":
            global _TRANSLATE_SEQ, _TRANSLATE_TARGET_URL
            body = self._read_json_body()
            with _TRANSLATE_COND:
                _TRANSLATE_SEQ += 1
                _TRANSLATE_TARGET_URL = (body.get("url") or "").strip()
                _TRANSLATE_COND.notify_all()
            self._send_json(200, {"ok": True, "seq": _TRANSLATE_SEQ})
        elif path == "/api/ext/translate_batch":
            body = self._read_json_body()
            texts = body.get("texts") or []
            if not isinstance(texts, list):
                self._send_json(400, {"ok": False, "error": "invalid_texts"})
                return
            tl = _resolve_translate_lang(body.get("tl") or "auto")
            translated = _translate_batch([str(x) for x in texts], tl)
            self._send_json(200, {"ok": True, "translated": translated, "tl": tl})
        elif path == "/api/ext/translate_config":
            body = self._read_json_body()
            tl = str(body.get("target_lang") or "auto").strip() or "auto"
            cfg = {"target_lang": tl}
            _save_translate_config(cfg)
            self._send_json(200, {"ok": True, **cfg})
        elif path == "/api/ext/toggle":
            body = self._read_json_body()
            ext_id = body.get("id", "")
            enabled = bool(body.get("enabled", True))
            res = ext_mgr.toggle_extension(ext_id, enabled)
            if ext_id == "deckybird-input" and res.get("ok"):
                _sync_controller_daemon(enabled)
            self._send_json(200, res)
        elif path == "/api/ext/config":
            body = self._read_json_body()
            self._send_json(200, ext_mgr.update_extension_config(body.get("id", ""), body))
        elif path == "/api/ext/install-url":
            body = self._read_json_body()
            try:
                res = ext_mgr.install_from_url(body.get("url", ""))
            except Exception as ex:
                res = {"ok": False, "error": str(ex)}
            self._send_json(200, res)
        elif path == "/api/ext/save-script":
            body = self._read_json_body()
            try:
                res = ext_mgr.save_userscript_code(
                    code=body.get("code", ""),
                    script_id=body.get("id", ""),
                    source_url=body.get("source_url", ""),
                )
            except Exception as ex:
                res = {"ok": False, "error": str(ex)}
            self._send_json(200, res)
        elif path == "/api/ext/check-updates":
            body = self._read_json_body()
            try:
                res = ext_mgr.check_userscript_updates(script_id=body.get("id", ""))
            except Exception as ex:
                res = {"ok": False, "error": str(ex)}
            self._send_json(200, res)
        elif path == "/api/ext/autoupdate":
            body = self._read_json_body()
            self._send_json(200, ext_mgr.set_autoupdate(body.get("enabled", True)))
        elif path == "/api/ext/install-file":
            body = self._read_json_body()
            try:
                raw = base64.b64decode(body.get("data_b64", ""))
                res = ext_mgr.install_from_bytes(body.get("filename", "ext.zip"), raw, source="local")
            except Exception as ex:
                res = {"ok": False, "error": str(ex)}
            self._send_json(200, res)
        elif path == "/api/ext/remove":
            body = self._read_json_body()
            self._send_json(200, ext_mgr.remove_custom_extension(body.get("id", "")))
        elif path == "/api/ext/storage":
            ext_id = (qs.get("ext") or ["default"])[0]
            area = (qs.get("area") or ["local"])[0]
            self._send_json(200, ext_mgr.handle_storage_api(ext_id, area, self._read_json_body()))
        elif path == "/api/ext/xhr":
            self._send_json(200, ext_mgr.handle_xhr_proxy(self._read_json_body()))
        else:
            self._send_json(404, {"ok": False, "error": "not_found"})


PAGE_SCRIPT_JS = ""
BRAVE_TRANSLATE_JS = ""


def find_brave_translate_script() -> str:
    for candidate in (
        os.path.join(SCRIPT_DIR, "brave_translate.js"),
        os.path.join(SCRIPT_DIR, "..", "share", "deckybird", "brave_translate.js"),
    ):
        if os.path.isfile(candidate):
            try:
                with open(candidate, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception:
                pass
    return ""


def tunnel_sockets(a, b):
    try:
        while True:
            r, _, _ = select.select([a, b], [], [], 30)
            if not r:
                continue
            for s in r:
                data = s.recv(65536)
                if not data:
                    return
                (b if s is a else a).sendall(data)
    except Exception:
        pass
    finally:
        for s in (a, b):
            try:
                s.close()
            except Exception:
                pass


class SelectiveProxyHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        pass

    def _handle_plain_http(self):
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length > 0 else None
            parsed = urllib.parse.urlparse(self.path)
            host = parsed.hostname or self.headers.get("Host", "").split(":")[0]
            port = parsed.port or 80
            req_path = parsed.path or "/"
            if parsed.query:
                req_path += "?" + parsed.query

            fwd_headers = {
                k: v for k, v in self.headers.items()
                if k.lower() not in ("host", "proxy-connection", "connection", "content-length", "accept-encoding")
            }
            fwd_headers["Host"] = self.headers.get("Host", host)
            fwd_headers["Accept-Encoding"] = "gzip, deflate"

            conn = http.client.HTTPConnection(host, port, timeout=25)
            conn.request(self.command, req_path, body=body, headers=fwd_headers)
            resp = conn.getresponse()
            resp_body = b"" if self.command == "HEAD" else resp.read()
            resp_headers = [
                (k, v) for k, v in resp.getheaders()
                if k.lower() not in ("transfer-encoding", "content-length", "connection")
            ]
            self._write_http_response(self.wfile, resp.status, resp_headers, resp_body, reason=resp.reason or "OK", is_head=(self.command == "HEAD"))
            conn.close()
        except Exception as ex:
            self.send_error(502, str(ex))

    def do_GET(self):
        self._handle_plain_http()

    def do_POST(self):
        self._handle_plain_http()

    def do_HEAD(self):
        self._handle_plain_http()

    def do_PUT(self):
        self._handle_plain_http()

    def do_DELETE(self):
        self._handle_plain_http()

    def do_OPTIONS(self):
        self._handle_plain_http()

    def do_CONNECT(self):
        host, _, port_str = self.path.partition(":")
        port = int(port_str or "443")

        if port != 443:
            try:
                remote = socket.create_connection((host, port), timeout=15)
            except Exception as ex:
                self.send_error(502, str(ex))
                return
            self.send_response(200, "Connection Established")
            self.end_headers()
            tunnel_sockets(self.connection, remote)
            return

        self.send_response(200, "Connection Established")
        self.end_headers()
        try:
            ctx = get_host_ssl_context(host)
            tls_conn = ctx.wrap_socket(self.connection, server_side=True)
        except Exception:
            return
        self._handle_tls_http(tls_conn, host)

    def _handle_tls_http(self, tls_conn, host):
        origin_conn = None
        try:
            rfile = tls_conn.makefile("rb")
            wfile = tls_conn.makefile("wb")
            while True:
                req_line = rfile.readline()
                if not req_line:
                    break
                parts = req_line.decode("latin-1").strip().split(" ", 2)
                if len(parts) < 2:
                    break
                method, path = parts[0], parts[1]

                headers = {}
                content_len = 0
                while True:
                    line = rfile.readline()
                    if not line or line in (b"\r\n", b"\n"):
                        break
                    k, _, v = line.decode("latin-1").partition(":")
                    kl = k.strip().lower()
                    headers[kl] = v.strip()
                    if kl == "content-length":
                        content_len = int(v.strip() or "0")

                body = rfile.read(content_len) if content_len > 0 else b""

                # 1. Local deckyloader.ru bridge API
                if host.lower() in TARGET_HOSTS and path.startswith("/__deckybird_api/") and is_decky_loader_installed():
                    api_sub = path[len("/__deckybird_api/"):]
                    target_url = f"http://127.0.0.1:{TORRENT_PORT}/api/decky/{api_sub}"
                    self._proxy_local_json(wfile, target_url, method, headers, body)
                    continue

                # 2. Local Extensions / Userscripts API (same-origin, zero CORS)
                if path.startswith("/__deckybird_ext_api/"):
                    sub = path[len("/__deckybird_ext_api/"):]
                    target_url = f"http://127.0.0.1:{CONTROL_PORT}/api/ext/{sub}"
                    self._proxy_local_json(wfile, target_url, method, headers, body)
                    continue

                # 3. uBlock Origin / Privacy Badger / DNR blocking
                ref_host = urllib.parse.urlparse(headers.get("referer", "")).hostname or ""
                blocked, reason, strip_cookies = ext_mgr.should_block_request(host, path, ref_host)
                if blocked:
                    self._write_http_response(wfile, 204, {"X-DeckyBird-Blocked": reason}, b"")
                    continue

                # 4. Decentraleyes local CDN cache
                cdn_hit = ext_mgr.try_decentraleyes(host, path)
                if cdn_hit is not None:
                    cdn_bytes, cdn_ctype = cdn_hit
                    self._write_http_response(
                        wfile, 200,
                        {"Content-Type": cdn_ctype, "X-DeckyBird-Decentraleyes": "local-hit"},
                        cdn_bytes,
                    )
                    continue

                # 5. Forward to origin
                fwd_headers = {
                    k: v for k, v in headers.items()
                    if k.lower() not in ("host", "proxy-connection", "connection", "content-length", "accept-encoding")
                }
                if strip_cookies:
                    fwd_headers.pop("cookie", None)
                fwd_headers["Host"] = host
                fwd_headers["Accept-Encoding"] = "gzip, deflate"

                resp = None
                for attempt in range(2):
                    if origin_conn is None:
                        origin_conn = http.client.HTTPSConnection(host, 443, timeout=25)
                    try:
                        origin_conn.request(method, path, body=body if body else None, headers=fwd_headers)
                        resp = origin_conn.getresponse()
                        break
                    except Exception:
                        try:
                            origin_conn.close()
                        except Exception:
                            pass
                        origin_conn = None
                        if attempt == 1:
                            raise

                resp_headers_list = resp.getheaders()
                for hk, hv in resp_headers_list:
                    if hk.lower() == "set-cookie":
                        ext_mgr.record_third_party_cookie(host, ref_host)

                resp_body = b"" if method == "HEAD" else resp.read()
                resp_headers = [
                    (k, v) for k, v in resp_headers_list
                    if k.lower() not in ("transfer-encoding", "content-length", "connection")
                ]

                ctype = (resp.getheader("Content-Type") or "").lower()
                cenc = (resp.getheader("Content-Encoding") or "").lower()

                if method != "HEAD" and resp.status == 200 and "text/html" in ctype:
                    if cenc == "gzip":
                        try:
                            resp_body = gzip.decompress(resp_body)
                            resp_headers = [(k, v) for k, v in resp_headers if k.lower() != "content-encoding"]
                        except Exception:
                            pass
                    elif cenc == "deflate":
                        try:
                            resp_body = zlib.decompress(resp_body)
                            resp_headers = [(k, v) for k, v in resp_headers if k.lower() != "content-encoding"]
                        except Exception:
                            pass

                    html = resp_body.decode("utf-8", errors="ignore")
                    full_url = f"https://{host}{path}"
                    maybe_capture_steam_avatar(host, html)
                    maybe_capture_shortcut_icon(host, full_url, html)
                    head_inj, body_inj = ext_mgr.get_injection_snippets(full_url)

                    if host.lower() in TARGET_HOSTS and PAGE_SCRIPT_JS and is_decky_loader_installed():
                        body_inj += f'\n<script id="deckybird-bridge">\n{PAGE_SCRIPT_JS}\n</script>\n'
                    if BRAVE_TRANSLATE_JS and host.lower() not in ("accounts.google.com", "accounts.youtube.com", "myaccount.google.com"):
                        body_inj += f'\n<script id="deckybird-brave-translate">\n{BRAVE_TRANSLATE_JS}\n</script>\n'

                    if head_inj or body_inj:
                        resp_headers = [
                            (k, v) for k, v in resp_headers
                            if k.lower() not in ("content-security-policy", "content-security-policy-report-only", "cache-control", "etag", "last-modified")
                        ]
                        resp_headers.append(("Cache-Control", "no-store"))
                        if head_inj:
                            h_idx = html.lower().find("<head>")
                            if h_idx != -1:
                                html = html[:h_idx + 6] + "\n" + head_inj + "\n" + html[h_idx + 6:]
                            else:
                                html = head_inj + "\n" + html
                        if body_inj:
                            b_idx = html.lower().rfind("</body>")
                            if b_idx != -1:
                                html = html[:b_idx] + "\n" + body_inj + "\n" + html[b_idx:]
                            else:
                                html += "\n" + body_inj
                        resp_body = html.encode("utf-8")

                self._write_http_response(wfile, resp.status, resp_headers, resp_body, reason=resp.reason or "OK", is_head=(method == "HEAD"))
                if (resp.getheader("Connection") or "").lower() == "close":
                    try:
                        origin_conn.close()
                    except Exception:
                        pass
                    origin_conn = None
        except Exception:
            pass
        finally:
            if origin_conn is not None:
                try:
                    origin_conn.close()
                except Exception:
                    pass
            try:
                tls_conn.close()
            except Exception:
                pass

    def _proxy_local_json(self, wfile, target_url, method, headers, body):
        try:
            req = urllib.request.Request(
                target_url,
                data=body if method in ("POST", "PUT") else None,
                headers={"Content-Type": headers.get("content-type", "application/json")},
                method=method,
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp_body = resp.read()
                status = resp.status
                ctype = resp.headers.get("Content-Type", "application/json")
        except Exception as ex:
            resp_body = json.dumps({"ok": False, "error": str(ex)}).encode("utf-8")
            status = 502
            ctype = "application/json"
        self._write_http_response(wfile, status, {"Content-Type": ctype}, resp_body)

    def _write_http_response(self, wfile, status, headers, body, reason="OK", is_head=False):
        out = [f"HTTP/1.1 {status} {reason}\r\n"]
        items = headers.items() if isinstance(headers, dict) else headers
        for k, v in items:
            out.append(f"{k}: {v}\r\n")
        if status not in (204, 304):
            out.append(f"Content-Length: {len(body)}\r\n")
        out.append("Connection: keep-alive\r\n\r\n")
        wfile.write("".join(out).encode("latin-1") + (b"" if (is_head or status in (204, 304)) else body))
        wfile.flush()


def main():
    ensure_bridge_certs()
    rebuild_ca_bundle()

    if "--init-only" in sys.argv:
        return

    global PAGE_SCRIPT_JS, BRAVE_TRANSLATE_JS
    PAGE_SCRIPT_JS = find_page_script()
    BRAVE_TRANSLATE_JS = find_brave_translate_script()
    ext_mgr.start_autoupdate_loop()
    if updater:
        updater.init_updater()

    ctrl_server = ThreadingHTTPServer(("127.0.0.1", CONTROL_PORT), ControlHandler)
    proxy_server = ThreadingHTTPServer(("127.0.0.1", PROXY_PORT), SelectiveProxyHandler)

    t_ctrl = threading.Thread(target=ctrl_server.serve_forever, daemon=True)
    t_ctrl.start()
    proxy_server.serve_forever()


if __name__ == "__main__":
    main()
