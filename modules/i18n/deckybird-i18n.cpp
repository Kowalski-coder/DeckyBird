#include <QString>
#include <cstdlib>
#include <cstring>
#include <dlfcn.h>
#include <fstream>
#include <string>
#include <unordered_map>

struct TransEntry {
    const char* en;
    const char* ru;
};

static const TransEntry kTranslations[] = {
    // Navigation & Page Context Menu
    {"Back", "Назад"},
    {"Forward", "Вперёд"},
    {"Reload", "Обновить"},
    {"Reload Without Cache", "Обновить без кэша"},
    {"Stop", "Остановить"},
    {"View Page Source", "Исходный код страницы"},
    {"Inspect Element", "Исследовать элемент"},
    {"Inspect", "Инструменты разработчика"},
    {"Take Screenshot...", "Сделать снимок экрана…"},
    {"Take Screenshot…", "Сделать снимок экрана…"},
    {"Report Website Issue...", "Сообщить о проблеме сайта…"},
    {"Report Website Issue…", "Сообщить о проблеме сайта…"},
    {"Full Screen", "На весь экран"},
    {"Exit Full Screen", "Выйти из полноэкранного режима"},

    // Editing
    {"Undo", "Отменить"},
    {"Redo", "Повторить"},
    {"Cut", "Вырезать"},
    {"Copy", "Копировать"},
    {"Paste", "Вставить"},
    {"Paste and Match Style", "Вставить без форматирования"},
    {"Delete", "Удалить"},
    {"Select All", "Выделить всё"},
    {"Look Up", "Найти"},
    {"Ignore Spelling", "Пропустить слово"},
    {"Learn Spelling", "Запомнить слово"},
    {"No Guesses Found", "Вариантов не найдено"},

    // Link / Image / Media Context Menus
    {"Open Link in New Tab", "Открыть ссылку в новой вкладке"},
    {"Open Link in New Window", "Открыть ссылку в новом окне"},
    {"Open Link in Private Window", "Открыть ссылку в приватном окне"},
    {"Copy Link", "Копировать адрес ссылки"},
    {"Copy Email Address", "Копировать email-адрес"},
    {"Copy Phone Number", "Копировать номер телефона"},
    {"Download Linked File", "Скачать файл по ссылке"},
    {"Save Link As...", "Сохранить ссылку как…"},
    {"Save Link As…", "Сохранить ссылку как…"},
    {"Open Image", "Открыть изображение"},
    {"Open Image in New Tab", "Открыть изображение в новой вкладке"},
    {"Copy Image", "Копировать изображение"},
    {"Copy Image Address", "Копировать адрес изображения"},
    {"Save Image As...", "Сохранить изображение как…"},
    {"Save Image As…", "Сохранить изображение как…"},
    {"Open Audio", "Открыть аудио"},
    {"Open Audio in New Tab", "Открыть аудио в новой вкладке"},
    {"Copy Audio Address", "Копировать адрес аудио"},
    {"Open Video", "Открыть видео"},
    {"Open Video in New Tab", "Открыть видео в новой вкладке"},
    {"Copy Video Address", "Копировать адрес видео"},
    {"Play", "Воспроизвести"},
    {"Pause", "Пауза"},
    {"Mute", "Выключить звук"},
    {"Unmute", "Включить звук"},
    {"Loop", "Повтор"},
    {"Show Controls", "Показать элементы управления"},
    {"Hide Controls", "Скрыть элементы управления"},
    {"Picture in Picture", "Картинка в картинке"},
    {"Exit Picture in Picture", "Выйти из режима «Картинка в картинке»"},

    // Main Menu, Tabs, Bookmarks, History, Downloads, Settings
    {"File", "Файл"},
    {"Edit", "Правка"},
    {"View", "Вид"},
    {"History", "История"},
    {"View History", "Показать историю"},
    {"Bookmarks", "Закладки"},
    {"Add Bookmark", "Добавить закладку"},
    {"Bookmark All Tabs...", "Добавить все вкладки в закладки…"},
    {"Bookmark All Tabs…", "Добавить все вкладки в закладки…"},
    {"Tools", "Инструменты"},
    {"Window", "Окно"},
    {"Help", "Справка"},
    {"New Tab", "Новая вкладка"},
    {"New Window", "Новое окно"},
    {"New Private Window", "Новое приватное окно"},
    {"Close Tab", "Закрыть вкладку"},
    {"Close Window", "Закрыть окно"},
    {"Reopen Closed Tab", "Открыть закрытую вкладку"},
    {"Duplicate Tab", "Дублировать вкладку"},
    {"Pin Tab", "Закрепить вкладку"},
    {"Unpin Tab", "Открепить вкладку"},
    {"Mute Tab", "Выключить звук вкладки"},
    {"Unmute Tab", "Включить звук вкладки"},
    {"Reload Tab", "Обновить вкладку"},
    {"Close Other Tabs", "Закрыть другие вкладки"},
    {"Close Tabs to Right", "Закрыть вкладки справа"},
    {"Always on Top", "Поверх всех окон"},
    {"Tab Layout", "Расположение вкладок"},
    {"Tabs on Top", "Вкладки сверху"},
    {"Tabs on the Side", "Вкладки сбоку"},
    {"Everything in the Sidebar", "Всё на боковой панели"},
    {"Downloads", "Загрузки"},
    {"Settings", "Настройки"},
    {"Settings...", "Настройки…"},
    {"Settings…", "Настройки…"},
    {"Quit", "Выход"},
    {"Exit", "Выход"},
    {"Zoom", "Масштаб"},
    {"Zoom In", "Увеличить"},
    {"Zoom Out", "Уменьшить"},
    {"Reset Zoom", "Сбросить масштаб"},
    {"Find in Page...", "Найти на странице…"},
    {"Find in Page…", "Найти на странице…"},
    {"Find Next", "Найти далее"},
    {"Find Previous", "Найти ранее"},
    {"Show Sidebar", "Показать боковую панель"},
    {"Hide Sidebar", "Скрыть боковую панель"},
    {"Show Bookmarks Bar", "Показывать панель закладок"},
    {"Bookmark This Page", "Добавить страницу в закладки"},
    {"Manage Bookmarks", "Управление закладками"},
    {"Show All History", "Показать всю историю"},
    {"Clear Browsing Data", "Очистить данные браузера"},
    {"Clear Browsing Data...", "Очистить данные браузера…"},
    {"Clear Browsing Data…", "Очистить данные браузера…"},
    {"About Ladybird", "О DeckyBird"},
    {"Check for Updates...", "Проверить обновления…"},
    {"Check for Updates…", "Проверить обновления…"},
    {"Update Available", "Обновление доступно"},
    {"Open File...", "Открыть файл…"},
    {"Open File…", "Открыть файл…"},
    {"Save Page As...", "Сохранить страницу как…"},
    {"Save Page As…", "Сохранить страницу как…"},
    {"Print...", "Печать…"},
    {"Print…", "Печать…"},
    {"Enable DevTools", "Включить DevTools"},
    {"Disable DevTools", "Отключить DevTools"},
    {"Force Dark Mode", "Принудительная тёмная тема"},
    {"Block Pop-ups", "Блокировать всплывающие окна"},
    {"Enable Scripting", "Включить JavaScript"},
    {"Task Manager", "Диспетчер задач"},
    {"Process Manager", "Диспетчер процессов"},
    {"Translation", "Перевод"},
    {"Translate", "Перевести"},
    {"Unload Tab", "Выгрузить вкладку"},
    {"Unload This and 1 Other Tab from the Same Site", "Выгрузить эту и ещё 1 вкладку с этого сайта"},
    {"Unload This and %1 Other Tabs from the Same Site", "Выгрузить эту и ещё %1 вкладок с этого сайта"},
    {"Unloads in %1 if it stays hidden", "Выгрузится через %1, если останется скрытой"},
    {"Statistics", "Статистика"},
    {"Open in Private Window", "Открыть в приватном окне"},
    {"Move to New Window", "Переместить в новое окно"},
    {"Search Tabs...", "Поиск по вкладкам…"},
    {"Search Tabs…", "Поиск по вкладкам…"},
    {"Start a Fresh Private Session...", "Начать новую приватную сессию…"},
    {"Start a Fresh Private Session…", "Начать новую приватную сессию…"},
    {"Report a Bug...", "Сообщить об ошибке…"},
    {"Report a Bug…", "Сообщить об ошибке…"},
    {"Send Feedback", "Отправить отзыв"},
    {"Connection is not secure", "Соединение не защищено"},
    {"Not secure", "Не защищено"},
    {"Close Current Tab", "Закрыть текущую вкладку"},
    {"Open Location...", "Открыть адрес…"},
    {"Open Location…", "Открыть адрес…"},
    {"Open Next Tab", "Следующая вкладка"},
    {"Open Previous Tab", "Предыдущая вкладка"},
    {"Move Focus Between Toolbar and Page", "Переключить фокус между панелью и страницей"},
    {"Downloads are still in progress.", "Загрузки ещё не завершены."},
    {"Context menu", "Контекстное меню"},
    {"Leave", "Покинуть"},
    {"Stay", "Остаться"},
    {"Extensions", "Расширения"},
    {"Manage Extensions", "Управление расширениями"},
    {"Pin to Toolbar", "Закрепить на панели"},
    {"Extensions are off in private windows", "Расширения отключены в приватных окнах"},
    {"Install Extension", "Установить расширение"},
    {"Extensions (*.xpi *.zip)", "Расширения (*.xpi *.zip)"},
    {"Update Extension", "Обновить расширение"},
    {"Add Extension", "Добавить расширение"},
    {"Review Extension", "Проверить расширение"},
    {"Replaces the copy loaded from a folder and erases its data.", "Заменит копию, загруженную из папки, и удалит её данные."},
    {"Update", "Обновить"},
    {"Allow", "Разрешить"},
    {"Deny", "Запретить"},
    {"I trust this extension", "Я доверяю этому расширению"},
    {"Extension Permissions", "Разрешения расширения"},

    // Common Dialog Buttons
    {"OK", "ОК"},
    {"Cancel", "Отмена"},
    {"Close", "Закрыть"},
    {"Save", "Сохранить"},
    {"Open", "Открыть"},
    {"Apply", "Применить"},
    {"Yes", "Да"},
    {"No", "Нет"},
};

static std::string strip_mnemonic(const char* src) {
    std::string out;
    if (!src) return out;
    for (size_t i = 0; src[i] != '\0'; ++i) {
        if (src[i] == '&') {
            if (src[i + 1] == '&') {
                out.push_back('&');
                ++i;
            }
            continue;
        }
        out.push_back(src[i]);
    }
    return out;
}

static std::unordered_map<std::string, std::string>& get_dict() {
    static bool initialized = false;
    static std::unordered_map<std::string, std::string> dict;
    if (initialized) return dict;
    initialized = true;

    const char* env_lang = std::getenv("DECKYBIRD_LANG");
    std::string lang = env_lang ? env_lang : "en";
    if (lang.empty()) lang = "en";

    const char* i18n_dir = std::getenv("DECKYBIRD_I18N_DIR");
    if (i18n_dir && *i18n_dir) {
        auto try_load = [&](const std::string& code) -> bool {
            std::string path = std::string(i18n_dir) + "/" + code + ".tsv";
            std::ifstream in(path);
            if (!in.is_open()) return false;
            std::string line;
            while (std::getline(in, line)) {
                size_t tab = line.find('\t');
                if (tab == std::string::npos || tab == 0) continue;
                std::string k = line.substr(0, tab);
                std::string v = line.substr(tab + 1);
                if (!v.empty() && v.back() == '\r') v.pop_back();
                if (!v.empty()) dict[k] = v;
            }
            return !dict.empty();
        };

        if (!try_load(lang)) {
            size_t dash = lang.find('-');
            if (dash != std::string::npos) {
                try_load(lang.substr(0, dash));
            }
        }
    }

    if (dict.empty() && lang == "ru") {
        for (const auto& item : kTranslations) {
            dict[item.en] = item.ru;
        }
    }
    if (dict.find("About Ladybird") == dict.end()) {
        dict["About Ladybird"] = "About DeckyBird";
    }
    return dict;
}

static const char* lookup_translation(const char* src) {
    if (!src || !*src) return nullptr;
    std::string clean = strip_mnemonic(src);
    if (clean.empty()) return nullptr;
    auto& dict = get_dict();
    auto it = dict.find(clean);
    if (it != dict.end()) {
        return it->second.c_str();
    }
    // Support %1 placeholder patterns (e.g. "Unload This and %1 Other Tabs from the Same Site")
    static thread_local std::string formatted;
    for (const auto& kv : dict) {
        size_t pos = kv.first.find("%1");
        if (pos == std::string::npos) continue;
        std::string prefix = kv.first.substr(0, pos);
        std::string suffix = kv.first.substr(pos + 2);
        if (clean.size() > prefix.size() + suffix.size() &&
            clean.compare(0, prefix.size(), prefix) == 0 &&
            clean.compare(clean.size() - suffix.size(), suffix.size(), suffix) == 0) {
            std::string arg = clean.substr(prefix.size(), clean.size() - prefix.size() - suffix.size());
            formatted = kv.second;
            size_t tpos = formatted.find("%1");
            if (tpos != std::string::npos) {
                formatted.replace(tpos, 2, arg);
            }
            return formatted.c_str();
        }
    }
    return nullptr;
}

static QString translate_qstring(const QString& text) {
    QByteArray utf8 = text.toUtf8();
    const char* ru = lookup_translation(utf8.constData());
    if (ru) {
        return QString::fromUtf8(ru);
    }
    return text;
}

extern "C" {

void _ZN7QAction7setTextERK7QString(void* self, const QString& text) {
    using Fn = void (*)(void*, const QString&);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN7QAction7setTextERK7QString"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr);
}

void _ZN7QActionC1ERK7QStringP7QObject(void* self, const QString& text, void* parent) {
    using Fn = void (*)(void*, const QString&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN7QActionC1ERK7QStringP7QObject"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr, parent);
}

void _ZN7QActionC2ERK7QStringP7QObject(void* self, const QString& text, void* parent) {
    using Fn = void (*)(void*, const QString&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN7QActionC2ERK7QStringP7QObject"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr, parent);
}

void _ZN5QMenu8setTitleERK7QString(void* self, const QString& title) {
    using Fn = void (*)(void*, const QString&);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN5QMenu8setTitleERK7QString"));
    if (!orig) return;
    QString tr = translate_qstring(title);
    orig(self, tr);
}

void _ZN5QMenuC1ERK7QStringP7QWidget(void* self, const QString& title, void* parent) {
    using Fn = void (*)(void*, const QString&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN5QMenuC1ERK7QStringP7QWidget"));
    if (!orig) return;
    QString tr = translate_qstring(title);
    orig(self, tr, parent);
}

void _ZN5QMenuC2ERK7QStringP7QWidget(void* self, const QString& title, void* parent) {
    using Fn = void (*)(void*, const QString&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN5QMenuC2ERK7QStringP7QWidget"));
    if (!orig) return;
    QString tr = translate_qstring(title);
    orig(self, tr, parent);
}

void _ZN15QAbstractButton7setTextERK7QString(void* self, const QString& text) {
    using Fn = void (*)(void*, const QString&);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN15QAbstractButton7setTextERK7QString"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr);
}

void _ZN6QLabel7setTextERK7QString(void* self, const QString& text) {
    using Fn = void (*)(void*, const QString&);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN6QLabel7setTextERK7QString"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr);
}

void _ZN6QLabelC1ERK7QStringP7QWidget6QFlagsIN2Qt10WindowTypeEE(void* self, const QString& text, void* parent, unsigned int flags) {
    using Fn = void (*)(void*, const QString&, void*, unsigned int);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN6QLabelC1ERK7QStringP7QWidget6QFlagsIN2Qt10WindowTypeEE"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr, parent, flags);
}

void _ZN6QLabelC2ERK7QStringP7QWidget6QFlagsIN2Qt10WindowTypeEE(void* self, const QString& text, void* parent, unsigned int flags) {
    using Fn = void (*)(void*, const QString&, void*, unsigned int);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN6QLabelC2ERK7QStringP7QWidget6QFlagsIN2Qt10WindowTypeEE"));
    if (!orig) return;
    QString tr = translate_qstring(text);
    orig(self, tr, parent, flags);
}

}
