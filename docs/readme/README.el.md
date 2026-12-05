<p align="center">
  <img src="../../assets/logo.png" alt="DeckyBird" width="520">
</p>

<p align="center">
  <b>Ένα πρόγραμμα περιήγησης βασισμένο στο <a href="https://github.com/LadybirdBrowser/ladybird">Ladybird</a>, προσαρμοσμένο για Steam Deck (SteamOS) και Linux.</b>
</p>

<p align="center">
  <a href="../../README.md">Русский</a> ·
  <a href="README.en.md">English</a> ·
  <a href="README.uk.md">Українська</a> ·
  <a href="README.be.md">Беларуская</a> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.fr.md">Français</a> ·
  <a href="README.es.md">Español</a> ·
  <a href="README.es-419.md">Español (Latam)</a> ·
  <a href="README.it.md">Italiano</a> ·
  <a href="README.pt.md">Português</a> ·
  <a href="README.pt-BR.md">Português (BR)</a> ·
  <a href="README.pl.md">Polski</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.zh-TW.md">繁體中文</a> ·
  <a href="README.cs.md">Čeština</a> ·
  <a href="README.nl.md">Nederlands</a> ·
  <a href="README.sv.md">Svenska</a> ·
  <a href="README.da.md">Dansk</a> ·
  <a href="README.fi.md">Suomi</a> ·
  <a href="README.no.md">Norsk</a> ·
  <a href="README.hu.md">Magyar</a> ·
  <a href="README.ro.md">Română</a> ·
  <a href="README.bg.md">Български</a> ·
  <a href="README.el.md">Ελληνικά</a> ·
  <a href="README.th.md">ไทย</a> ·
  <a href="README.vi.md">Tiếng Việt</a> ·
  <a href="README.id.md">Bahasa Indonesia</a>
</p>

---

## Κύρια χαρακτηριστικά

- 🎮 **Steam Big Picture-style Start Page**: shortcut carousel (`TorrentBird`, `DeckyLoader.ru`, `ProtonDB`) with custom site shortcuts (auto-fetching icons on open), top search bar with quick search engine switcher, system tray (network, battery, clock, Steam avatar after login), built-in Steam Big Picture UI sounds, Steam on-screen keyboard on `A` in search, and adaptive Gamepad / Keyboard & Mouse hints.
- 🕹️ **Gamepad, Trackpad & Touch Support**: left stick & D-Pad navigation, right stick & trackpad cursor (`controller_neptune_gamepad+mouse.vdf`), `L1`/`R1` tab switching, `B`/`X`/`Y` history & reload, kinetic touch scrolling, and crisp 1:1 rendering in Gamescope.
- 📥 **Built-in Torrent Client `TorrentBird` (`2.2.0`)**: works out of the box with bundled `transmission-daemon` and `systemd --user` background service (`deckybird-torrent.service`), intercepts `magnet:` and `.torrent`. Works standalone without Decky Loader, or installs/updates the QAM plugin when Decky Loader is present.
- 📱 **Web Apps (Steam)**: create isolated web apps added directly to your Steam Library (**Non-Steam**) and launched without address bar or tabs (hidden when Steam is not installed).
- 🧩 **[deckyloader.ru](https://deckyloader.ru) Integration**: install, update, and remove Decky Loader plugins in one click when Decky Loader is installed.
- 🔌 **Extensions & Userscripts**: built-in **`[VOT] - Voice Over Translation`**, **`uBlock Origin`**, **`Decentraleyes`**, **`GhostPrint`**, **`Privacy Badger`**, plus a `.user.js` userscript manager with code editor and auto-updates.
- 🛡️ **Mintsifry Certificates & Ad Blocking**: built-in Russian root CA toggle and preset adblock lists (`EasyList`, `EasyPrivacy`, `EasyList Cookie`, `RU AdList`).
- 🌍 **Multi-language UI**: automatically adapts menus, settings, and start page to the system or Steam language (30 languages).
- 🔒 **Modern Ladybird Core (`2026.49.1`)**: Passkeys (WebAuthn), WebRTC camera via PipeWire, OPFS, VA-API hardware video decoding, and disabled upstream update checks.

---

## Εγκατάσταση και εκκίνηση

Download the latest `DeckyBird.AppImage` from Releases, make it executable, and run it:

```bash
chmod +x DeckyBird.AppImage
./DeckyBird.AppImage
```

---

## Μεταγλώττιση και ενημερώσεις

See [Update/UPDATE_GUIDE.md](../../Update/UPDATE_GUIDE.md) for instructions on updating Ladybird and building `DeckyBird.AppImage`.

---

## ☕ Υποστηρίξτε το έργο

If you enjoy **DeckyBird** and want to support its development:

<p align="center">
  <a href="https://boosty.to/kowalski1997/donate">
    <img src="https://img.shields.io/badge/Support_Author-Boosty-orange?style=for-the-badge&logo=boosty&logoColor=white" alt="Υποστηρίξτε τον δημιουργό στο Boosty" height="42">
  </a>
</p>

<p align="center">
  👉 <b><a href="https://boosty.to/kowalski1997/donate">Υποστηρίξτε τον δημιουργό στο Boosty</a></b> 🧡
</p>
