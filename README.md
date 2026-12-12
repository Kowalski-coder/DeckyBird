<p align="center">
  <img src="assets/logo.png" alt="DeckyBird" width="520">
</p>

<p align="center">
  <b>Браузер на базе <a href="https://github.com/LadybirdBrowser/ladybird">Ladybird</a>, адаптированный для Steam Deck (SteamOS) и Linux.</b>
</p>

<p align="center">
  <a href="README.md">Русский</a> ·
  <a href="docs/readme/README.en.md">English</a> ·
  <a href="docs/readme/README.uk.md">Українська</a> ·
  <a href="docs/readme/README.be.md">Беларуская</a> ·
  <a href="docs/readme/README.de.md">Deutsch</a> ·
  <a href="docs/readme/README.fr.md">Français</a> ·
  <a href="docs/readme/README.es.md">Español</a> ·
  <a href="docs/readme/README.es-419.md">Español (Latam)</a> ·
  <a href="docs/readme/README.it.md">Italiano</a> ·
  <a href="docs/readme/README.pt.md">Português</a> ·
  <a href="docs/readme/README.pt-BR.md">Português (BR)</a> ·
  <a href="docs/readme/README.pl.md">Polski</a> ·
  <a href="docs/readme/README.tr.md">Türkçe</a> ·
  <a href="docs/readme/README.ja.md">日本語</a> ·
  <a href="docs/readme/README.ko.md">한국어</a> ·
  <a href="docs/readme/README.zh-CN.md">简体中文</a> ·
  <a href="docs/readme/README.zh-TW.md">繁體中文</a> ·
  <a href="docs/readme/README.cs.md">Čeština</a> ·
  <a href="docs/readme/README.nl.md">Nederlands</a> ·
  <a href="docs/readme/README.sv.md">Svenska</a> ·
  <a href="docs/readme/README.da.md">Dansk</a> ·
  <a href="docs/readme/README.fi.md">Suomi</a> ·
  <a href="docs/readme/README.no.md">Norsk</a> ·
  <a href="docs/readme/README.hu.md">Magyar</a> ·
  <a href="docs/readme/README.ro.md">Română</a> ·
  <a href="docs/readme/README.bg.md">Български</a> ·
  <a href="docs/readme/README.el.md">Ελληνικά</a> ·
  <a href="docs/readme/README.th.md">ไทย</a> ·
  <a href="docs/readme/README.vi.md">Tiếng Việt</a> ·
  <a href="docs/readme/README.id.md">Bahasa Indonesia</a>
</p>

---

## Основные возможности

- 🎮 **Стартовая страница в стиле Steam Big Picture**:
  - Карусель ярлыков (`TorrentBird`, `DeckyLoader.ru`, `ProtonDB`) с возможностью добавления и удаления собственных сайтов (иконки подтягиваются автоматически сразу или после первого открытия сайта).
  - Верхняя строка поиска с быстрым переключением поисковой системы, системными индикаторами (сеть, батарея, часы) и кнопкой **Steam** с подтягиванием аватарки после входа в аккаунт.
  - Встроенные оригинальные звуки интерфейса Steam Big Picture и автоматический вызов экранной клавиатуры Steam при нажатии `A` в строке поиска.
  - Адаптивные экранные подсказки: по умолчанию отображаются иконки геймпада Steam Deck, а при вводе с физической клавиатуры они переключаются на клавиатурные (движение курсора трекпадом или правым стиком не сбивает режим).
- 🕹️ **Управление с геймпада, трекпадов и тачскрина**: навигация левым стиком и крестовиной, курсор на правом стике и трекпаде (`controller_neptune_gamepad+mouse.vdf`), `L1`/`R1` для переключения вкладок, `B`/`X`/`Y` для навигации и обновления, свайпы на тачскрине с инерцией и чёткий рендеринг 1:1 в Gamescope.
- 📥 **Встроенный торрент-клиент `TorrentBird`**:
  - Работает из коробки благодаря встроенному `transmission-daemon` и фоновой службе `systemd --user` (`deckybird-torrent.service`), перехватывает `magnet:` и `.torrent`.
  - Если Decky Loader не установлен — работает напрямую без предложений установки плагина; при наличии Decky Loader позволяет установить или обновить плагин `TorrentBird` (включая обновление со старого `TorrentWolf`) в один клик.
- 📱 **Веб-приложения (Steam)**: создание изолированных веб-приложений для любого сайта с добавлением в библиотеку Steam (раздел **«Сторонние»**) и запуском без адресной строки и вкладок. Если Steam не установлен, кнопка веб-приложений скрывается.
- 🧩 **Интеграция с [deckyloader.ru](https://deckyloader.ru)**: при наличии установленного Decky Loader позволяет устанавливать, обновлять и удалять плагины прямо со страницы сайта; без Decky Loader сайт открывается как обычная веб-страница.
- 🔌 **Расширения и пользовательские скрипты**: встроенные **`[VOT] - Voice Over Translation`** и **`DeckyShield`** (блокировка рекламы, защита от трекеров, анти-фингерпринтинг и локальный кэш CDN), а также менеджер `.user.js` скриптов с редактором кода и автообновлением.
- 🌐 **Встроенный переводчик страниц**: перевод текста на текущей странице на месте через пункт контекстного меню **«Перевести»** с автоопределением исходного языка, переключением целевого языка (по умолчанию — язык системы/Steam) и возвратом к оригиналу.
- 🛡️ **Сертификаты Минцифры и блокировка рекламы**: встроенные корневые сертификаты Минцифры с переключателем на главной странице и предустановленные фильтры (`EasyList`, `EasyPrivacy`, `EasyList Cookie`, `RU AdList`).
- 🌍 **Мультиязычность**: автоматическая синхронизация интерфейса (Qt-меню, настройки, стартовая страница, веб-приложения и расширения) с языком Steam (30 языков). Если Steam не установлен, на главной странице слева от строки поиска появляется ручной переключатель языка.
- 🔒 **Актуальная база Ladybird**: поддержка Passkeys (WebAuthn), камеры в WebRTC через PipeWire, OPFS, постоянного IndexedDB, Pointer Lock API, WebGL 2, аппаратного декодирования видео VA-API и принудительное отключение встроенной проверки обновлений Ladybird.

---

## Установка и запуск

Скачайте последний `DeckyBird.AppImage` со страницы релизов, сделайте его исполняемым и запустите:

```bash
chmod +x DeckyBird.AppImage
./DeckyBird.AppImage
```

---

## Сборка и обновления

Инструкция по обновлению до новых версий Ladybird и сборке `DeckyBird.AppImage` находится в [Update/UPDATE_GUIDE.md](Update/UPDATE_GUIDE.md).

---

## ☕ Поддержка проекта

Если вам нравится **DeckyBird** и вы хотите поддержать дальнейшее развитие проекта:

<p align="center">
  <a href="https://boosty.to/kowalski1997/donate">
    <img src="https://img.shields.io/badge/Support_Author-Boosty-orange?style=for-the-badge&logo=boosty&logoColor=white" alt="Поддержать на Boosty" height="42">
  </a>
</p>

<p align="center">
  👉 <b><a href="https://boosty.to/kowalski1997/donate">Поддержать автора на Boosty (Donate)</a></b> 🧡
</p>
