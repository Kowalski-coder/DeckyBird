(function () {
    "use strict";
    if (window._deckyBirdI18nInstalled) return;
    window._deckyBirdI18nInstalled = true;

    const RU_DICT = {
        // Common & Settings Tabs
        "Settings": "Настройки",
        "Search settings": "Поиск в настройках",
        "Appearance": "Внешний вид",
        "Search": "Поиск",
        "Browsing": "Просмотр",
        "Memory": "Память",
        "Privacy": "Приватность",
        "Privacy & Security": "Приватность и защита",
        "Permissions": "Разрешения",
        "Blocking": "Блокировка",
        "Content": "Содержимое",
        "Feedback": "Обратная связь",
        "Advanced": "Дополнительно",
        "Startup and browsing": "Запуск и просмотр",
        "Privacy and security": "Приватность и защита",
        "Content blocking": "Блокировка контента",
        "Languages": "Языки",
        "Network": "Сеть",
        "Startup": "Запуск",
        "Services": "Сервисы",
        "Tabs": "Вкладки",
        "Downloads": "Загрузки",
        "Bookmarks": "Закладки",
        "History": "История",
        "Crash Reports": "Отчёты о сбоях",
        "About Ladybird": "О DeckyBird",
        "Version": "Версия",

        // Appearance
        "Theme": "Тема оформления",
        "Interface theme": "Тема интерфейса",
        "Website color scheme": "Цветовая схема сайтов",
        "Accent color": "Акцентный цвет",
        "The colors of tabs, toolbars, menus and highlights.": "Цвета вкладок, панелей, меню и выделений.",
        "Websites": "Веб-сайты",
        "Whether websites are asked to show their light or dark design.": "Запрашивать у сайтов светлое или тёмное оформление.",
        "Darken web pages that don't provide a dark theme of their own.": "Затемнять веб-страницы без собственной тёмной темы.",
        "Layout": "Макет",
        "Tabs on top": "Вкладки сверху",
        "Tabs on the side": "Вкладки сбоку",
        "Everything in the sidebar": "Всё на боковой панели",
        "Only when hovering the navigation toolbar": "Только при наведении на панель навигации",
        "None": "Нет",
        "System": "Системная",
        "Light": "Светлая",
        "Dark": "Тёмная",
        "Force dark mode": "Принудительная тёмная тема",
        "Force dark mode on websites": "Принудительная тёмная тема для сайтов",
        "Enable force dark mode": "Включить принудительную тёмную тему",
        "Tab bar": "Панель вкладок",
        "Tab layout": "Расположение вкладок",
        "Horizontal tabs": "Горизонтальные вкладки",
        "Vertical tabs": "Вертикальные вкладки",
        "Vertical tabs (icons only)": "Вертикальные вкладки (только иконки)",
        "Expand on hover": "Раскрывать при наведении",
        "Sidebar position": "Позиция боковой панели",
        "Left": "Слева",
        "Right": "Справа",
        "Toolbars": "Панели инструментов",
        "Show system menu bar": "Показывать системную строку меню",
        "Show bookmarks bar": "Показывать панель закладок",
        "Always": "Всегда",
        "Never": "Никогда",
        "On hover": "При наведении",
        "On new tab": "На новой вкладке",
        "Default page zoom": "Масштаб страниц по умолчанию",
        "Zoom": "Масштаб",

        // Startup & Search
        "On startup": "При запуске",
        "New tab page": "Страница новой вкладки",
        "New tab page URL": "Адрес новой вкладки",
        "Restore previous session": "Восстанавливать предыдущую сессию",
        "Restore previous windows and tabs": "Восстанавливать предыдущие окна и вкладки",
        "Open a new tab page": "Открывать страницу новой вкладки",
        "Website languages": "Языки сайтов",
        "Languages that websites are asked to use, in order of preference.": "Предпочитаемые языки для отображения сайтов.",
        "Edit...": "Изменить…",
        "Edit…": "Изменить…",
        "Use autoscrolling": "Использовать автопрокрутку",
        "Scroll pages by pressing the middle mouse button and moving the mouse.": "Прокрутка страниц нажатием средней кнопки мыши и движением курсора.",
        "Paste with the middle mouse button": "Вставка средней кнопкой мыши",
        "Paste text from the clipboard when the middle mouse button is clicked.": "Вставлять текст из буфера обмена по нажатию средней кнопки мыши.",
        "Default search engine": "Поисковая система по умолчанию",
        "Search engine": "Поисковая система",
        "Custom search engines…": "Пользовательские поисковики…",
        "Custom search engines": "Пользовательские поисковики",
        "Show search suggestions": "Показывать поисковые подсказки",
        "Search suggestions": "Поисковые подсказки",
        "Add": "Добавить",
        "Save": "Сохранить",
        "Save changes": "Сохранить изменения",
        "Cancel": "Отмена",
        "Delete": "Удалить",
        "Remove": "Удалить",
        "Edit": "Изменить",
        "Close": "Закрыть",
        "Reset": "Сбросить",
        "Clear": "Очистить",
        "Clear...": "Очистить…",
        "Clear…": "Очистить…",
        "Name": "Название",
        "URL": "Адрес (URL)",

        // Privacy, Blocking & Feedback
        "Browsing data": "Данные браузера",
        "Clear browsing data": "Очистить данные браузера",
        "Global Privacy Control": "Global Privacy Control",
        "Tell websites not to sell or share your data.": "Сообщать сайтам не продавать и не передавать ваши данные.",
        "Automatic connections": "Автоматические подключения",
        "Allow automatic service connections": "Разрешить фоновые подключения сервисов",
        "Filter list updates": "Обновление списков фильтров",
        "Update checks": "Проверка обновлений",
        "Block ads, trackers and more": "Блокировать рекламу, трекеры и прочее",
        "Filter lists": "Списки фильтров",
        "Update enabled lists": "Обновить активные списки",
        "Add filter list...": "Добавить список…",
        "Add filter list…": "Добавить список…",
        "Show language-specific lists": "Показать региональные списки",
        "Custom filters": "Пользовательские фильтры",
        "Show Feedback button in toolbar": "Показывать кнопку отзыва на панели",
        "Ask me": "Спрашивать меня",
        "Never send": "Никогда не отправлять",
        "Nothing is kept": "Ничего не сохраняется",
        "Open folder": "Открыть папку",
        "Ladybird cannot determine or set the default browser on this system.": "Не удалось определить или назначить браузер по умолчанию в этой системе.",

        // Browsing & Memory
        "Scrolling": "Прокрутка",
        "Enable autoscroll": "Включить автопрокрутку",
        "Enable primary paste": "Вставка средней кнопкой мыши",
        "Tab discarding": "Выгрузка неактивных вкладок",
        "Discard hidden tabs after": "Выгружать скрытые вкладки через",
        "minutes": "минут",

        // Privacy & Permissions & Blocking
        "Tracking prevention": "Защита от отслеживания",
        "Send Global Privacy Control": "Отправлять сигнал Global Privacy Control",
        "Crash reporting": "Отчёты о сбоях",
        "Autoplay": "Автовоспроизведение",
        "Geolocation": "Геолокация",
        "Microphone": "Микрофон",
        "Notifications": "Уведомления",
        "Ask": "Спрашивать",
        "Allow": "Разрешить",
        "Block": "Блокировать",
        "Allow all": "Разрешать всё",
        "Block audio": "Блокировать звук",
        "Block all": "Блокировать всё",
        "Content blocking": "Блокировка контента",
        "Enable content blocking": "Включить блокировщик контента",
        "Built-in filter lists": "Встроенные списки фильтров",
        "Custom filter lists": "Пользовательские списки",
        "Disabled sites": "Исключения (сайты)",

        // Network & Advanced
        "DNS": "DNS",
        "Proxy": "Прокси",
        "Updates": "Обновления",
        "Check for updates": "Проверять обновления",
        "Background networking": "Фоновая сеть",
        "Default browser": "Браузер по умолчанию",
        "Make default": "Сделать по умолчанию",
        "Set as default": "Назначить по умолчанию",
        "Ladybird is your default browser": "DeckyBird выбран браузером по умолчанию",
        "Ladybird is not your default browser": "DeckyBird не выбран браузером по умолчанию",

        // Bookmarks / History / Downloads
        "Search bookmarks": "Поиск в закладках",
        "Add bookmark": "Добавить закладку",
        "New folder": "Новая папка",
        "Import bookmarks": "Импорт закладок",
        "Export bookmarks": "Экспорт закладок",
        "Search history": "Поиск в истории",
        "Clear history": "Очистить историю",
        "Today": "Сегодня",
        "Yesterday": "Вчера",
        "Search downloads": "Поиск в загрузках",
        "Clear downloads": "Очистить список загрузок",
        "Open": "Открыть",
        "Show in folder": "Показать в папке",
        "Retry": "Повторить",
        "No downloads yet": "Загрузок пока нет",
        "No bookmarks yet": "Закладок пока нет",
        "No history yet": "История пуста",

        // 2026.49.0 Settings & About-pages additions
        "Settings categories": "Категории настроек",
        "No settings match this search.": "Нет настроек, соответствующих запросу.",
        "Harbor": "Гавань",
        "Glacier": "Ледник",
        "Lagoon": "Лагуна",
        "Moss": "Мох",
        "Saffron": "Шафран",
        "Copper": "Медь",
        "Cherry": "Вишня",
        "Blossom": "Цветение",
        "Lavender": "Лаванда",
        "Darken web pages that don’t provide a dark theme of their own.": "Затемнять веб-страницы без собственной тёмной темы.",
        "Overrides…": "Исключения…",
        "Overrides...": "Исключения…",
        "Expand vertical tabs on hover when collapsed": "Раскрывать вертикальные вкладки при наведении",
        "Show tab search button": "Показывать кнопку поиска по вкладкам",
        "Show sidebar button": "Показывать кнопку боковой панели",
        "Always show scrollbars": "Всегда показывать полосы прокрутки",
        "Use client-side window decorations": "Использовать собственную рамку окна",
        "Use custom title bar and window controls instead of the system window frame.": "Использовать встроенный заголовок и кнопки окна вместо системной рамки.",
        "Only on the new tab page": "Только на новой вкладке",
        "Restore default": "Сбросить по умолчанию",
        "Unload tabs you haven’t looked at": "Выгружать неактивные вкладки",
        "Free the memory of tabs in the background. A tab reloads when you return to it. Tabs that play sound, download, or have unsaved changes stay loaded.": "Освобождать память фоновых вкладок. Вкладка перезагрузится при возврате к ней. Вкладки со звуком, загрузками или несохранёнными данными остаются активными.",
        "After 30 minutes": "Через 30 минут",
        "After 1 hour": "Через 1 час",
        "After 2 hours": "Через 2 часа",
        "After 4 hours": "Через 4 часа",
        "After 8 hours": "Через 8 часов",
        "Let tabs share a process": "Разрешить вкладкам делить процесс",
        "Tabs that share a process use less memory, but if one of them crashes, the others crash with it. Tabs of the same subdomain are on mail.example.com, and tabs of the same site are anywhere on example.com.": "Вкладки в одном процессе потребляют меньше памяти, но сбой одной затронет остальные. Общий поддомен — например, mail.example.com, общий сайт — весь example.com.",
        "Same subdomain": "Один поддомен",
        "Same site": "Один сайт",
        "Passkeys": "Ключи доступа (Passkeys)",
        "Passkeys in Ladybird": "Ключи доступа в DeckyBird",
        "Ladybird keeps the passkeys that you create with it on this device. Passkeys on a security key are not listed here.": "DeckyBird хранит созданные ключи доступа на этом устройстве. Ключи на аппаратных токенах здесь не отображаются.",
        "Show…": "Показать…",
        "Show...": "Показать…",
        "Services are automatic connections Ladybird makes for browser features in the background. These controls do not affect normal browsing or actions you explicitly request, such as updating filter lists.": "Сервисы — это фоновые подключения браузера. Эти настройки не влияют на обычный просмотр сайтов или действия, запущенные вами вручную.",
        "Let individually enabled services connect in the background.": "Разрешить включённым сервисам подключаться в фоне.",
        "Periodically download updates for enabled filter list subscriptions.": "Периодически загружать обновления для включённых списков фильтров.",
        "Automatic service connections are paused. Individual service choices are preserved.": "Фоновые подключения сервисов приостановлены. Индивидуальные настройки сохранены.",
        "Sites can play audio and video on their own.": "Сайты могут автоматически воспроизводить аудио и видео.",
        "This setting is controlled via the command line": "Эта настройка задаётся через командную строку",
        "Allow audio and video": "Разрешить аудио и видео",
        "Block audio and video": "Блокировать аудио и видео",
        "Exceptions…": "Исключения…",
        "Exceptions...": "Исключения…",
        "Camera": "Камера",
        "Sites can ask to use your camera.": "Сайты могут запрашивать доступ к камере.",
        "Location": "Геолокация",
        "Sites can ask to know your location.": "Сайты могут запрашивать ваше местоположение.",
        "Sites can ask to use your microphone.": "Сайты могут запрашивать доступ к микрофону.",
        "Sites can ask to send you notifications.": "Сайты могут запрашивать отправку уведомлений.",
        "Add a filter list maintained by a source you trust. Automatic updates reveal your IP address to that source.": "Добавьте список фильтров из надёжного источника. При автообновлении источник видит ваш IP-адрес.",
        "Filter list URL": "URL списка фильтров",
        "Or import an Adblock-compatible list stored on this computer.": "Или импортируйте совместимый с Adblock список с этого устройства.",
        "Import list…": "Импортировать список…",
        "Import list...": "Импортировать список…",
        "Turned off on": "Отключено на сайтах",
        "Add Adblock-compatible rules, one per line.": "Добавьте правила в формате Adblock, по одному на строку.",
        "Reports are kept on this computer until you review them": "Отчёты хранятся на этом устройстве до проверки",
        "Review reports": "Просмотреть отчёты",
        "Open the folder containing saved crash reports.": "Открыть папку с сохранёнными отчётами о сбоях.",
        "DNS provider": "DNS-провайдер",
        "System DNS": "Системный DNS",
        "Custom DNS server": "Свой DNS-сервер",
        "Type": "Тип",
        "Validate DNSSEC locally": "Проверять DNSSEC локально",
        "DNS server (IP or hostname)": "DNS-сервер (IP или домен)",
        "Port": "Порт",
        "Developer": "Для разработчиков",
        "Filter configuration keys": "Фильтр ключей конфигурации",
        "Choose languages for websites in order of preference": "Выберите языки для сайтов в порядке предпочтения",
        "Select a language to add…": "Выберите язык для добавления…",
        "Manage custom search engines": "Управление поисковыми системами",
        "Search engine name": "Название поисковой системы",
        "Example": "Пример",
        "Search URL": "URL поиска",
        "Use %s as a placeholder for the search query": "Используйте %s вместо поискового запроса",
        "Suggestions URL (optional)": "URL подсказок (необязательно)",
        "Use %s for the query. The response must use the OpenSearch JSON format.": "Используйте %s для запроса. Ответ должен быть в формате OpenSearch JSON.",
        "Add engine": "Добавить поисковик",
        "Site exceptions": "Исключения для сайтов",
        "Site policy": "Правило для сайта",
        "Add site": "Добавить сайт",
        "Remove all sites": "Удалить все сайты",
        "Sites without an override use the default setting.": "Для сайтов без исключения действует настройка по умолчанию.",
        "Reset all": "Сбросить всё",
        "Remove browsing data from:": "Удалить данные за:",
        "Last hour": "Последний час",
        "Last 4 hours": "Последние 4 часа",
        "All time": "Всё время",
        "Cached files": "Кэшированные файлы",
        "Remove items that help pages load faster": "Удалить данные, ускоряющие загрузку страниц",
        "Browsing history": "История посещений",
        "Remove visited pages from history and address bar suggestions": "Удалить посещённые страницы из истории и подсказок адресной строки",
        "Download history": "История загрузок",
        "Remove records of downloaded files, but keep the files themselves": "Удалить записи о загрузках, но сохранить сами файлы",
        "Cookies and site data": "Файлы cookie и данные сайтов",
        "Remove items that may sign you out of most sites": "Удалить данные, после чего может потребоваться повторный вход",
        "Remove data": "Удалить данные",
        "Bookmark folders": "Папки закладок",
        "Bookmarks bar": "Панель закладок",
        "Bookmark options": "Параметры закладок",
        "Import from HTML…": "Импорт из HTML…",
        "Export to HTML…": "Экспорт в HTML…",
        "Clear finished": "Очистить завершённые",
        "Loading downloads…": "Загрузка списка…",
        "Clear history…": "Очистить историю…",
        "Loading history…": "Загрузка истории…",
        "Load more": "Загрузить ещё",
        "Delete all": "Удалить все",
        "Send all": "Отправить все",
        "No crash reports waiting": "Нет ожидающих отчётов о сбоях",
        "Crash report settings": "Настройки отчётов о сбоях",
        "Send": "Отправить",
        "What were you doing? (optional)": "Что вы делали в этот момент? (необязательно)",
        "Include website addresses": "Включать адреса сайтов",
        "Crash details, Ladybird version and the kind of system it runs on.": "Подробности сбоя, версия браузера и тип системы.",
        "Show report": "Показать отчёт",
        "Crash reports": "Отчёты о сбоях",
        "Minimum tab width": "Минимальная ширина вкладки",
        "Show home button": "Показывать кнопку «Домой»",
        "DNS server": "DNS-сервер",
        "Use system DNS for": "Использовать системный DNS для",
        "Path": "Путь",
        "Extensions": "Расширения",
        "Install from file…": "Установить из файла…",
        "Install or update from file…": "Установить или обновить из файла…",
        "To update an installed extension, install its new version from a file. There’s no need to remove the old one first, which would erase the extension’s data.": "Чтобы обновить установленное расширение, установите его новую версию из файла. Удалять старую версию не нужно — иначе данные расширения сотрутся.",
        "Allow user scripts": "Разрешить пользовательские скрипты",
        "Loaded from a folder until Ladybird closes.": "Загружено из папки до закрытия Ladybird.",
        "Unsigned extensions are blocked in Advanced settings.": "Неподписанные расширения заблокированы в разделе «Дополнительно».",
        "Not running. A copy loaded from a folder is in use.": "Не работает. Используется копия, загруженная из папки.",
        "Copy": "Копия",
        "Works in all windows, including private windows.": "Работает во всех окнах, включая приватные.",
        "Userscripts (Beta)": "Пользовательские скрипты (бета)",
        "Preinstalled": "Предустановлено",
        "Installed": "Установлено",
        "No extensions installed.": "Нет установленных расширений.",
        "Extensions run in private windows only if you allow it. Only install extensions from files that you trust: an extension may read and change the pages it has access to.": "Расширения работают в приватных окнах, только если вы это разрешите. Устанавливайте расширения только из проверенных файлов: расширение может читать и изменять страницы, к которым имеет доступ.",
        "Run in private windows": "Запускать в приватных окнах",
        "Allows the extension to see and change what you do in private windows.": "Позволяет расширению видеть и изменять ваши действия в приватных окнах.",
        "This extension doesn’t support private windows.": "Это расширение не поддерживает приватные окна.",
        "Unavailable because the extension can’t be read.": "Недоступно, так как не удалось прочитать расширение.",
        "Review…": "Проверить…",
        "Keep a process ready for new tabs": "Держать процесс наготове для новых вкладок",
        "Opens new tabs faster, but uses more memory.": "Ускоряет открытие новых вкладок, но расходует больше памяти.",
        "Управление браузером с геймпада: курсор, клики, прокрутка и горячие клавиши.": "Управление браузером с геймпада: курсор, клики, прокрутка и горячие клавиши.",
        "Auto-update userscripts": "Автообновление скриптов",
        "Check for updates": "Проверить обновления",
        "+ New script": "+ Новый скрипт",
        "Paste direct link to .user.js (GitHub, GreasyFork, etc.)…": "Вставьте прямую ссылку на .user.js (GitHub, GreasyFork и т.д.)…",
        "Install": "Установить",
        "Upload .user.js": "Загрузить .user.js",
        "No userscripts installed.": "Пользовательские скрипты не добавлены.",
        "Enabled": "Включено",
        "Options": "Настройки",
        "Permissions unavailable.": "Разрешения недоступны.",
        "No permissions needed.": "Разрешения не требуются.",
        "Removed when Ladybird restarts.": "Будет удалено после перезапуска DeckyBird.",
        "Couldn’t be removed. Try again.": "Не удалось удалить. Попробуйте ещё раз.",
        "Disabled when Ladybird restarts.": "Будет отключено после перезапуска DeckyBird.",
        "Updates when Ladybird restarts.": "Обновится после перезапуска DeckyBird.",
        "Not running.": "Не запущено.",
        "Bridge service unavailable.": "Сервис DeckyBird недоступен.",

        // Advanced ("Дополнительно") config variables (Ladybird 2026.51.2)
        "Show WebContent process ID in tab titles": "Показывать ID процесса WebContent в заголовках вкладок",
        "Append the active WebContent process ID to each tab title and tooltip.": "Добавлять идентификатор активного процесса WebContent к заголовку и подсказке каждой вкладки.",
        "Show Debug menu": "Показывать меню отладки",
        "Show the Debug menu, with tools for inspecting Ladybird itself.": "Показывать меню «Отладка» с инструментами для диагностики самого браузера.",
        "Show tab performance monitor": "Показывать монитор производительности вкладок",
        "Show Tab Performance Monitor": "Показывать монитор производительности вкладок",
        "Show per-tab CPU, estimated owned memory, network rates and compositor frame rate in the toolbar.": "Отображать на панели инструментов загрузку ЦП, память, скорость сети и FPS композитора для каждой вкладки.",
        "Vertical tab hover expansion delay": "Задержка раскрытия вертикальных вкладок при наведении",
        "Delay in milliseconds before collapsed vertical tabs begin expanding on hover. Set to 0 to expand immediately.": "Задержка в миллисекундах перед раскрытием свёрнутых вертикальных вкладок при наведении. Укажите 0 для мгновенного раскрытия.",
        "Vertical tab hover expansion animation duration": "Длительность анимации раскрытия вертикальных вкладок",
        "Duration in milliseconds of the vertical tab hover expansion animation. Set to 0 to disable the animation.": "Длительность анимации раскрытия вертикальных вкладок при наведении в миллисекундах. Укажите 0, чтобы отключить анимацию.",
        "Maximum disk cache size": "Максимальный размер дискового кэша",
        "Limit the space used for the HTTP disk cache, in MiB.": "Ограничить объём дискового кэша HTTP (в МиБ).",
        "Maximum connections per download": "Максимум подключений на одну загрузку",
        "Download a file over up to this many parallel connections when the server supports byte ranges. Set to 1 to always download over a single connection.": "Загружать файл в указанное число параллельных потоков, если сервер поддерживает диапазоны байтов. Укажите 1 для загрузки в один поток.",
        "Split downloads without server validators": "Разделять загрузки без валидаторов сервера",
        "Allow multi-connection downloads even when the server sends no ETag or Last-Modified header, without which the browser cannot verify that every connection is being served the same file.": "Разрешать многопоточную загрузку, даже если сервер не передаёт ETag или Last-Modified (без них браузер не может проверить целостность файла между потоками).",
        "Restart stalled download connections": "Перезапускать зависшие соединения загрузки",
        "When one connection of a multi-connection download stops receiving data, drop it and request the rest of its byte range over a new connection.": "Если одно из соединений многопоточной загрузки перестаёт получать данные, сбросить его и запросить остаток диапазона через новое соединение.",
        "Disable HDR surfaces": "Отключить HDR-поверхности",
        "Draw HDR content into the page tone-mapped to SDR, instead of letting the window server show it in high dynamic range.": "Отображать HDR-содержимое с преобразованием в SDR вместо вывода в расширенном динамическом диапазоне через оконный сервер.",
        "Offer to trust self-signed certificates": "Предлагать доверять самоподписанным сертификатам",
        "When a site presents a self-signed certificate, ask whether to trust it until Ladybird is closed, instead of refusing to connect. Meant for local and development servers: on a public site, a self-signed certificate may mean someone is intercepting the connection.": "Если сайт предъявляет самоподписанный сертификат, спрашивать о доверии до закрытия браузера вместо отказа в подключении. Предназначено для локальных и тестовых серверов.",
        "Offer to trust any certificate that fails verification": "Предлагать доверять любым недействительным сертификатам",
        "Also ask for certificates that fail verification for any other reason, such as one that has expired, was issued for another site, or comes from an issuer Ladybird doesn't trust. Any of these may mean someone is intercepting the connection.": "Также запрашивать доверие для просроченных, выданных для другого сайта или недоверенных сертификатов. Любой из этих признаков может указывать на перехват соединения.",
        "Allow unsigned extensions": "Разрешать неподписанные расширения",
        "You’ll need to confirm each installation. Turn this off and restart Ladybird to block unsigned extensions.": "Каждую установку потребуется подтверждать вручную. Отключите этот параметр и перезапустите браузер, чтобы заблокировать неподписанные расширения.",
        "Update check interval": "Интервал проверки обновлений",
        "Minutes between update checks after the one at startup, at least 5.": "Интервал в минутах между проверками обновлений после запуска (минимум 5).",
        "Show feedback button": "Показывать кнопку обратной связи",
        "Auto": "Авто",
        "UDP": "UDP",
        "TLS": "TLS",
        "HTTPS": "HTTPS",
        "Update Available": "Обновление доступно",
        "Обновление доступно": "Обновление доступно"
    };

    let ACTIVE_DICT = { "About Ladybird": "About DeckyBird" };
    let LOWER_DICT = { "about ladybird": "About DeckyBird" };

    function setActiveDict(d) {
        ACTIVE_DICT = d || {};
        LOWER_DICT = {};
        for (const [k, v] of Object.entries(ACTIVE_DICT)) {
            LOWER_DICT[k.toLowerCase()] = v;
        }
    }

    // Bootstrap from cache or Russian fallback
    try {
        const cached = JSON.parse(localStorage.getItem("deckybird_i18n_cache") || "null");
        if (cached && cached.dict) {
            setActiveDict(cached.dict);
        } else if ((navigator.language || "").toLowerCase().startsWith("ru")) {
            setActiveDict(RU_DICT);
        }
    } catch (_) {
        if ((navigator.language || "").toLowerCase().startsWith("ru")) {
            setActiveDict(RU_DICT);
        }
    }

    function translateStr(s) {
        if (!s) return s;
        const trimmed = s.trim();
        if (!trimmed) return s;
        const hit = ACTIVE_DICT[trimmed] || LOWER_DICT[trimmed.toLowerCase()];
        if (!hit) return s;
        return s.replace(trimmed, hit);
    }

    function translateNode(root) {
        if (!root) return;
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
            const p = node.parentElement;
            if (!p || p.tagName === "SCRIPT" || p.tagName === "STYLE" || p.tagName === "CODE") continue;
            const t = translateStr(node.nodeValue);
            if (t !== node.nodeValue) node.nodeValue = t;
        }
        if (root.querySelectorAll) {
            root.querySelectorAll("[placeholder], [title], [aria-label]").forEach((el) => {
                for (const attr of ["placeholder", "title", "aria-label"]) {
                    const val = el.getAttribute(attr);
                    if (val) {
                        const t = translateStr(val);
                        if (t !== val) el.setAttribute(attr, t);
                    }
                }
            });
        }
    }

    function hideUpdateCheckControls() {
        for (const id of ["update-checks", "enable-update-checks"]) {
            const el = document.getElementById(id);
            if (!el) continue;
            const row = el.closest(".control-row, .switch-row") || el.parentElement;
            if (row) row.style.display = "none";
        }
    }

    function hideFeedbackSection() {
        const btn = document.getElementById("tab-button-feedback");
        const panel = document.getElementById("tab-feedback");
        if (btn) btn.style.display = "none";
        if (panel) panel.style.display = "none";
        const picker = document.getElementById("section-picker");
        if (picker) {
            const opt = picker.querySelector('option[value="feedback"]');
            if (opt) {
                opt.hidden = true;
                opt.disabled = true;
            }
        }
        if (btn && btn.classList.contains("active")) {
            const first = document.getElementById("tab-button-appearance");
            if (first) first.click();
        }
    }

    function syncRemoteDict() {
        fetch("http://127.0.0.1:8406/api/i18n/dict")
            .then(r => r.json())
            .then(d => {
                if (d && d.ok && d.dict) {
                    const dict = d.lang === "ru" ? Object.assign({}, RU_DICT, d.dict) : d.dict;
                    setActiveDict(dict);
                    try { localStorage.setItem("deckybird_i18n_cache", JSON.stringify({ lang: d.lang, dict })); } catch (_) {}
                    translateNode(document.body || document.documentElement);
                    if (document.title) document.title = translateStr(document.title);
                }
            })
            .catch(() => {});
    }

    function setupDownloadsShowInFolderHook() {
        if (!window.location.href.startsWith("about:downloads")) return;
        document.addEventListener("click", (e) => {
            const btn = e.target.closest ? e.target.closest("button.download-action") : null;
            if (!btn) return;
            const dir = (btn.getAttribute("title") || "").trim();
            if (!dir.startsWith("/")) return;
            const entry = btn.closest(".download-entry");
            const nameEl = entry ? entry.querySelector(".download-name") : null;
            const name = nameEl ? nameEl.textContent.trim() : "";
            e.preventDefault();
            e.stopPropagation();
            fetch("http://127.0.0.1:8404/api/open-folder", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ path: dir, name })
            }).catch(() => {});
        }, true);
    }

    function init() {
        setupDownloadsShowInFolderHook();
        hideUpdateCheckControls();
        hideFeedbackSection();
        translateNode(document.body || document.documentElement);
        if (document.title) document.title = translateStr(document.title);
        syncRemoteDict();
        const obs = new MutationObserver((mutations) => {
            for (const m of mutations) {
                for (const n of m.addedNodes) {
                    if (n.nodeType === 1) translateNode(n);
                    else if (n.nodeType === 3 && n.parentElement) translateNode(n.parentElement);
                }
            }
        });
        obs.observe(document.documentElement, { childList: true, subtree: true });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();
