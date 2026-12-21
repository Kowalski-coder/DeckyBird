#include <QAction>
#include <QApplication>
#include <QCoreApplication>
#include <QDir>
#include <QElapsedTimer>
#include <QEvent>
#include <QFileInfo>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QLabel>
#include <QGuiApplication>
#include <QInputMethod>
#include <QInputMethodEvent>
#include <QKeyEvent>
#include <QLineEdit>
#include <QMainWindow>
#include <QMenu>
#include <QMessageBox>
#include <QMouseEvent>
#include <QPointer>
#include <QPointingDevice>
#include <QProcess>
#include <QProgressDialog>
#include <QPushButton>
#include <QStackedWidget>
#include <QString>
#include <QTabBar>
#include <QTimer>
#include <QToolButton>
#include <QTouchEvent>
#include <QUrl>
#include <QUrlQuery>
#include <QWheelEvent>
#include <QWidget>
#include <cmath>
#include <cstdlib>
#include <dlfcn.h>
#include <fcntl.h>
#include <string>
#include <thread>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>

static bool is_webapp_mode() {
    static int cached = -1;
    if (cached == -1) {
        const char* env = std::getenv("DECKYBIRD_WEBAPP");
        cached = (env && env[0] == '1') ? 1 : 0;
    }
    return cached == 1;
}

static bool is_gamescope_mode() {
    static int cached = -1;
    if (cached == -1) {
        const char* gs = std::getenv("GAMESCOPE_WAYLAND_DISPLAY");
        const char* desk = std::getenv("XDG_CURRENT_DESKTOP");
        cached = ((gs && gs[0] != '\0') || (desk && std::string(desk) == "gamescope")) ? 1 : 0;
    }
    return cached == 1;
}

static QMenu* get_button_menu(QWidget* w) {
    if (auto* btn = qobject_cast<QToolButton*>(w)) return btn->menu();
    if (auto* pbtn = qobject_cast<QPushButton*>(w)) return pbtn->menu();
    return nullptr;
}

static bool is_chrome_widget(QWidget* w) {
    if (!w) return false;
    QString name = w->objectName();
    if (name == QStringLiteral("LadybirdToolbarContainer") ||
        name == QStringLiteral("LadybirdBookmarksBar") ||
        name == QStringLiteral("LadybirdBookmarksBarContainer") ||
        name == QStringLiteral("LadybirdMenuBar") ||
        name == QStringLiteral("LadybirdNewTabButton") ||
        name == QStringLiteral("LadybirdNavigationToolbar")) {
        return true;
    }
    if (qobject_cast<QTabBar*>(w) != nullptr) {
        return true;
    }
    if (QMenu* m = get_button_menu(w)) {
        if (m->objectName() == QStringLiteral("LadybirdMenu")) {
            return true;
        }
    }
    return false;
}

class WebAppLayoutFilter final : public QObject {
public:
    QPointer<QWidget> page_col;
    QPointer<QWidget> col_parent;
    bool adjusting { false };

    WebAppLayoutFilter(QWidget* col, QWidget* parent)
        : QObject(parent), page_col(col), col_parent(parent) {}

    bool eventFilter(QObject* watched, QEvent* event) override {
        if (!adjusting && page_col && col_parent &&
            (event->type() == QEvent::Resize || event->type() == QEvent::Move || event->type() == QEvent::LayoutRequest)) {
            if (watched == col_parent || watched == page_col) {
                QRect target(0, 0, col_parent->width(), col_parent->height());
                if (page_col->geometry() != target) {
                    adjusting = true;
                    page_col->setGeometry(target);
                    page_col->raise();
                    adjusting = false;
                }
            }
        }
        return QObject::eventFilter(watched, event);
    }
};

static void hide_webapp_chrome(QWidget* root) {
    if (!root) return;
    const auto children = root->findChildren<QWidget*>();
    for (QWidget* child : children) {
        if (!child) continue;
        if (is_chrome_widget(child)) {
            child->setMaximumHeight(0);
            child->hide();
            if (QMenu* m = get_button_menu(child)) {
                if (m->objectName() == QStringLiteral("LadybirdMenu")) {
                    if (QWidget* p = child->parentWidget()) {
                        if (p != root) {
                            p->setMaximumHeight(0);
                            p->hide();
                        }
                    }
                }
            }
        }
    }

    // Collapse m_toolbar_placeholder inside m_page_column and stretch m_page_column to (0, 0, w, h)
    if (auto* stack = root->findChild<QStackedWidget*>()) {
        if (QWidget* page_col = stack->parentWidget()) {
            for (QObject* obj : page_col->children()) {
                if (auto* w = qobject_cast<QWidget*>(obj)) {
                    if (w != stack) {
                        w->setMaximumHeight(0);
                        w->hide();
                    }
                }
            }
            if (QWidget* col_parent = page_col->parentWidget()) {
                for (QObject* obj : col_parent->children()) {
                    if (auto* w = qobject_cast<QWidget*>(obj)) {
                        if (w != page_col && !w->isAncestorOf(stack)) {
                            w->setMaximumHeight(0);
                            w->hide();
                        }
                    }
                }
                if (!col_parent->property("deckybird_layout_filter").toBool()) {
                    col_parent->setProperty("deckybird_layout_filter", true);
                    auto* flt = new WebAppLayoutFilter(page_col, col_parent);
                    col_parent->installEventFilter(flt);
                    page_col->installEventFilter(flt);
                }
                page_col->setGeometry(0, 0, col_parent->width(), col_parent->height());
                page_col->raise();
            }
        }
    }
}

static void open_deckybird_url(const QString& url) {
    QString exe = QCoreApplication::applicationFilePath();
    if (exe.isEmpty()) {
        exe = QStringLiteral("ladybird");
    }
    QProcess::startDetached(exe, QStringList{url});
}

static void extract_current_page_info(QWidget* ctx_widget, QString& out_url, QString& out_title) {
    QWidget* win = ctx_widget ? ctx_widget->window() : nullptr;
    if (!win) win = QApplication::activeWindow();
    if (!win) return;

    out_title = win->windowTitle();
    const auto edits = win->findChildren<QLineEdit*>();
    for (QLineEdit* edit : edits) {
        if (!edit || !edit->isVisible()) continue;
        QString txt = edit->text().trimmed();
        if (!txt.isEmpty()) {
            out_url = txt;
            break;
        }
    }
}

static bool is_internal_browser_url(const QString& url) {
    QString u = url.trimmed().toLower();
    if (u.isEmpty()) return true;
    return u.startsWith(QStringLiteral("about:")) ||
           u.startsWith(QStringLiteral("resource:")) ||
           u.startsWith(QStringLiteral("http://127.0.0.1:8406")) ||
           u.startsWith(QStringLiteral("https://127.0.0.1:8406")) ||
           u.startsWith(QStringLiteral("http://localhost:8406")) ||
           u.startsWith(QStringLiteral("https://localhost:8406"));
}

static bool is_web_content_view(QObject* obj) {
    if (!obj || !obj->isWidgetType()) return false;
    const char* cls = obj->metaObject()->className();
    return cls && std::string(cls).find("WebContentView") != std::string::npos;
}

static bool is_controller_lmb_held() {
    int fd = ::open("/dev/shm/deckybird_ctrl_lmb", O_RDONLY);
    if (fd < 0) return false;
    char ch = '0';
    ssize_t n = ::read(fd, &ch, 1);
    ::close(fd);
    return (n == 1 && ch == '1');
}

static void request_open_folder_select(const QString& full_path) {
    if (full_path.isEmpty()) return;
    QByteArray path_utf8 = full_path.toUtf8();
    std::string path_str(path_utf8.constData(), static_cast<size_t>(path_utf8.size()));

    std::thread([path_str]() {
        QJsonObject obj;
        obj.insert(QStringLiteral("path"), QString::fromUtf8(path_str.data(), static_cast<qsizetype>(path_str.size())));
        QByteArray json_body = QJsonDocument(obj).toJson(QJsonDocument::Compact);

        int fd = ::socket(AF_INET, SOCK_STREAM, 0);
        if (fd >= 0) {
            struct timeval tv{2, 0};
            ::setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
            ::setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
            sockaddr_in addr{};
            addr.sin_family = AF_INET;
            addr.sin_port = htons(8404);
            addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
            if (::connect(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) == 0) {
                std::string req =
                    "POST /api/open-folder HTTP/1.1\r\n"
                    "Host: 127.0.0.1:8404\r\n"
                    "Content-Type: application/json\r\n"
                    "Connection: close\r\n"
                    "Content-Length: " + std::to_string(json_body.size()) + "\r\n\r\n";
                req.append(json_body.constData(), static_cast<size_t>(json_body.size()));
                size_t sent = 0;
                while (sent < req.size()) {
                    ssize_t n = ::send(fd, req.data() + sent, req.size() - sent, 0);
                    if (n <= 0) break;
                    sent += static_cast<size_t>(n);
                }
                char buf[256];
                ::recv(fd, buf, sizeof(buf), 0);
                ::close(fd);
                return;
            }
            ::close(fd);
        }

        // Fallback if deckybird-torrent-service is not running
        QString uri = QUrl::fromLocalFile(QString::fromUtf8(path_str.data(), static_cast<qsizetype>(path_str.size()))).toString(QUrl::FullyEncoded);
        QProcess::startDetached(QStringLiteral("gdbus"), {
            QStringLiteral("call"), QStringLiteral("--session"),
            QStringLiteral("--dest"), QStringLiteral("org.freedesktop.FileManager1"),
            QStringLiteral("--object-path"), QStringLiteral("/org/freedesktop/FileManager1"),
            QStringLiteral("--method"), QStringLiteral("org.freedesktop.FileManager1.ShowItems"),
            QStringLiteral("['%1']").arg(uri), QString()
        });
    }).detach();
}

static bool handle_show_in_files_click(QObject* watched, QEvent* event) {
    if (event->type() != QEvent::MouseButtonRelease) return false;
    auto* btn = qobject_cast<QToolButton*>(watched);
    if (!btn) return false;
    auto* me = static_cast<QMouseEvent*>(event);
    if (me->button() != Qt::LeftButton || !btn->rect().contains(me->pos())) return false;

    QString tt = btn->toolTip().trimmed();
    if (tt != QStringLiteral("Show in Files") &&
        tt != QStringLiteral("Show in Finder") &&
        tt != QStringLiteral("Show in Explorer") &&
        tt != QStringLiteral("Показать в папке")) {
        return false;
    }

    QWidget* parent = btn->parentWidget();
    if (!parent) return false;

    const auto labels = parent->findChildren<QLabel*>();
    for (QLabel* lbl : labels) {
        QString ltt = lbl->toolTip().trimmed();
        if (ltt.startsWith(QLatin1Char('/')) && QFileInfo::exists(ltt)) {
            request_open_folder_select(ltt);
            me->accept();
            return true;
        }
    }
    return false;
}

class TouchScrollFilter final : public QObject {
public:
    QPointer<QWidget> target;
    QPointF start_pos;
    QPointF last_pos;
    bool active { false };
    bool dragging { false };
    bool mouse_active { false };
    bool mouse_dragging { false };
    bool replaying_mouse { false };
    double accum_x { 0.0 };
    double accum_y { 0.0 };
    double vel_x { 0.0 };
    double vel_y { 0.0 };
    QElapsedTimer move_timer;
    qint64 last_move_ms { 0 };
    QTimer* inertia_timer { nullptr };
    QElapsedTimer inertia_frame_timer;
    Qt::KeyboardModifiers mouse_mods { Qt::NoModifier };

    explicit TouchScrollFilter(QObject* parent = nullptr) : QObject(parent) {
        inertia_timer = new QTimer(this);
        inertia_timer->setInterval(8);
        QObject::connect(inertia_timer, &QTimer::timeout, this, [this]() {
            if (!target || !target->isVisible()) {
                stop_inertia();
                return;
            }
            qint64 dt_ms = inertia_frame_timer.restart();
            if (dt_ms <= 0) dt_ms = 8;
            if (dt_ms > 50) dt_ms = 50;

            double dt = static_cast<double>(dt_ms);
            send_scroll_delta(target, last_pos, QPointF(vel_x * dt, vel_y * dt), Qt::ScrollMomentum);

            double decay = std::exp(-dt / 320.0);
            vel_x *= decay;
            vel_y *= decay;
            if (std::hypot(vel_x, vel_y) < 0.03) {
                stop_inertia();
            }
        });
    }

    void stop_inertia() {
        if (inertia_timer && inertia_timer->isActive()) {
            inertia_timer->stop();
        }
        vel_x = 0.0;
        vel_y = 0.0;
    }

    void reset_velocity() {
        stop_inertia();
        move_timer.restart();
        last_move_ms = 0;
        vel_x = 0.0;
        vel_y = 0.0;
    }

    void record_velocity(const QPointF& delta) {
        qint64 now = move_timer.elapsed();
        qint64 dt = now - last_move_ms;
        last_move_ms = now;
        if (dt > 0 && dt < 120) {
            double inst_vx = delta.x() / static_cast<double>(dt);
            double inst_vy = delta.y() / static_cast<double>(dt);
            vel_x = vel_x * 0.45 + inst_vx * 0.55;
            vel_y = vel_y * 0.45 + inst_vy * 0.55;
        }
    }

    void maybe_start_inertia() {
        qint64 since_last = move_timer.elapsed() - last_move_ms;
        if (since_last <= 80 && std::hypot(vel_x, vel_y) >= 0.15) {
            // Cap max fling speed to avoid extreme jumps
            double max_v = 3.5;
            double speed = std::hypot(vel_x, vel_y);
            if (speed > max_v) {
                vel_x *= (max_v / speed);
                vel_y *= (max_v / speed);
            }
            inertia_frame_timer.restart();
            inertia_timer->start();
        } else {
            stop_inertia();
        }
    }

    static QPointingDevice* touch_pad_device() {
        static QPointingDevice* dev = new QPointingDevice(
            QStringLiteral("DeckyBirdTouchScroll"),
            0,
            QInputDevice::DeviceType::TouchPad,
            QPointingDevice::PointerType::Finger,
            QInputDevice::Capability::Position | QInputDevice::Capability::Scroll,
            1,
            0
        );
        return dev;
    }

    void send_scroll_delta(QWidget* w, const QPointF& pos, const QPointF& delta, Qt::ScrollPhase phase = Qt::ScrollUpdate) {
        accum_x += delta.x();
        accum_y += delta.y();
        int dx = static_cast<int>(std::trunc(accum_x));
        int dy = static_cast<int>(std::trunc(accum_y));
        accum_x -= dx;
        accum_y -= dy;
        if (dx == 0 && dy == 0) return;

        QPointF gpos = w->mapToGlobal(pos);
        static bool const is_wayland = QGuiApplication::platformName().startsWith(QStringLiteral("wayland"));
        if (is_wayland) {
            // On Wayland, Ladybird multiplies angleDelta by (4 / 12) = 1/3 when source != MouseEventNotSynthesized.
            QWheelEvent we(
                pos,
                gpos,
                QPoint(0, 0),
                QPoint(dx * 3, dy * 3),
                Qt::NoButton,
                Qt::NoModifier,
                phase,
                false,
                Qt::MouseEventSynthesizedByApplication,
                touch_pad_device()
            );
            QCoreApplication::sendEvent(w, &we);
        } else {
            // On X11/Gamescope, TouchPad pointingDevice + pixelDelta triggers precise_wheel_delta() with 0 animation lag.
            QWheelEvent we(
                pos,
                gpos,
                QPoint(dx, dy),
                QPoint(0, 0),
                Qt::NoButton,
                Qt::NoModifier,
                phase,
                false,
                Qt::MouseEventNotSynthesized,
                touch_pad_device()
            );
            QCoreApplication::sendEvent(w, &we);
        }
    }

    bool eventFilter(QObject* watched, QEvent* event) override {
        if (handle_show_in_files_click(watched, event)) {
            return true;
        }
        if (replaying_mouse || !is_web_content_view(watched)) {
            return QObject::eventFilter(watched, event);
        }
        auto* w = static_cast<QWidget*>(watched);
        switch (event->type()) {
            case QEvent::InputMethod: {
                if (is_gamescope_mode()) break;
                auto* ime = static_cast<QInputMethodEvent*>(event);
                QString committed = ime->commitString();
                if (!committed.isEmpty()) {
                    for (int i = 0; i < committed.size(); ++i) {
                        QChar ch = committed.at(i);
                        int key = 0;
                        QString txt(ch);
                        if (ch == QLatin1Char('\n') || ch == QLatin1Char('\r')) {
                            key = Qt::Key_Return;
                            txt = QStringLiteral("\r");
                        } else if (ch == QLatin1Char('\b')) {
                            key = Qt::Key_Backspace;
                            txt.clear();
                        } else if (ch == QLatin1Char('\t')) {
                            key = Qt::Key_Tab;
                            txt = QStringLiteral("\t");
                        }
                        QKeyEvent kp(QEvent::KeyPress, key, Qt::NoModifier, txt);
                        QKeyEvent kr(QEvent::KeyRelease, key, Qt::NoModifier, txt);
                        QCoreApplication::sendEvent(w, &kp);
                        QCoreApplication::sendEvent(w, &kr);
                    }
                    ime->accept();
                    return true;
                }
                break;
            }
            case QEvent::TouchBegin: {
                auto* te = static_cast<QTouchEvent*>(event);
                if (te->points().size() == 1) {
                    target = w;
                    start_pos = te->points().first().position();
                    last_pos = start_pos;
                    active = true;
                    dragging = false;
                    accum_x = 0.0;
                    accum_y = 0.0;
                    reset_velocity();
                    te->accept();
                    return true;
                }
                active = false;
                break;
            }
            case QEvent::TouchUpdate: {
                if (!active || target != w) break;
                auto* te = static_cast<QTouchEvent*>(event);
                if (te->points().size() != 1) {
                    active = false;
                    break;
                }
                QPointF pos = te->points().first().position();
                if (!dragging) {
                    QPointF total = pos - start_pos;
                    if (std::hypot(total.x(), total.y()) >= 8.0) {
                        dragging = true;
                        last_pos = pos;
                        move_timer.restart();
                        last_move_ms = 0;
                    }
                } else {
                    QPointF delta = pos - last_pos;
                    last_pos = pos;
                    record_velocity(delta);
                    send_scroll_delta(w, pos, delta);
                }
                te->accept();
                return true;
            }
            case QEvent::TouchEnd:
            case QEvent::TouchCancel: {
                if (!active || target != w) break;
                auto* te = static_cast<QTouchEvent*>(event);
                bool was_dragging = dragging;
                QPointF end_pos = te->points().isEmpty() ? last_pos : te->points().first().position();
                active = false;
                dragging = false;
                if (was_dragging && event->type() == QEvent::TouchEnd) {
                    maybe_start_inertia();
                } else if (!was_dragging && event->type() == QEvent::TouchEnd) {
                    QPointF gpos = w->mapToGlobal(end_pos);
                    replaying_mouse = true;
                    QMouseEvent press_ev(QEvent::MouseButtonPress, end_pos, gpos, Qt::LeftButton, Qt::LeftButton, Qt::NoModifier);
                    QMouseEvent release_ev(QEvent::MouseButtonRelease, end_pos, gpos, Qt::LeftButton, Qt::NoButton, Qt::NoModifier);
                    QCoreApplication::sendEvent(w, &press_ev);
                    QCoreApplication::sendEvent(w, &release_ev);
                    replaying_mouse = false;
                }
                te->accept();
                return true;
            }
            case QEvent::MouseButtonPress: {
                if (!is_gamescope_mode()) break;
                auto* me = static_cast<QMouseEvent*>(event);
                if (me->button() == Qt::LeftButton && !is_controller_lmb_held()) {
                    target = w;
                    start_pos = me->position();
                    last_pos = start_pos;
                    mouse_mods = me->modifiers();
                    mouse_active = true;
                    mouse_dragging = false;
                    accum_x = 0.0;
                    accum_y = 0.0;
                    reset_velocity();
                    me->accept();
                    return true;
                }
                break;
            }
            case QEvent::MouseMove: {
                if (!mouse_active || target != w) break;
                auto* me = static_cast<QMouseEvent*>(event);
                if (!(me->buttons() & Qt::LeftButton)) {
                    mouse_active = false;
                    mouse_dragging = false;
                    break;
                }
                QPointF pos = me->position();
                if (!mouse_dragging) {
                    QPointF total = pos - start_pos;
                    if (std::hypot(total.x(), total.y()) >= 8.0) {
                        mouse_dragging = true;
                        last_pos = pos;
                        move_timer.restart();
                        last_move_ms = 0;
                    }
                } else {
                    QPointF delta = pos - last_pos;
                    last_pos = pos;
                    record_velocity(delta);
                    send_scroll_delta(w, pos, delta);
                }
                me->accept();
                return true;
            }
            case QEvent::MouseButtonRelease: {
                if (!mouse_active || target != w) break;
                auto* me = static_cast<QMouseEvent*>(event);
                if (me->button() == Qt::LeftButton) {
                    bool was_dragging = mouse_dragging;
                    QPointF end_pos = me->position();
                    mouse_active = false;
                    mouse_dragging = false;
                    if (was_dragging) {
                        maybe_start_inertia();
                    } else {
                        QPointF gpos = w->mapToGlobal(end_pos);
                        replaying_mouse = true;
                        QMouseEvent press_ev(QEvent::MouseButtonPress, end_pos, gpos, Qt::LeftButton, Qt::LeftButton, mouse_mods);
                        QMouseEvent release_ev(QEvent::MouseButtonRelease, end_pos, gpos, Qt::LeftButton, Qt::NoButton, mouse_mods);
                        QCoreApplication::sendEvent(w, &press_ev);
                        QCoreApplication::sendEvent(w, &release_ev);
                        replaying_mouse = false;
                    }
                    me->accept();
                    return true;
                }
                break;
            }
            default:
                break;
        }
        return QObject::eventFilter(watched, event);
    }
};

static bool read_update_state(QJsonObject& out) {
    QFile f(QStringLiteral("/dev/shm/deckybird_update_state.json"));
    if (!f.open(QIODevice::ReadOnly)) return false;
    QJsonDocument doc = QJsonDocument::fromJson(f.readAll());
    if (!doc.isObject()) return false;
    out = doc.object();
    return true;
}

static bool is_update_available() {
    QJsonObject st;
    if (!read_update_state(st)) return false;
    return st.value(QStringLiteral("available")).toBool(false) &&
           !st.value(QStringLiteral("installed")).toBool(false);
}

static QJsonObject http_request_bridge(const QByteArray& method, const QByteArray& path) {
    int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return {};
    struct timeval tv{2, 0};
    ::setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    ::setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(8406);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (::connect(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) != 0) {
        ::close(fd);
        return {};
    }
    QByteArray req = method + " " + path + " HTTP/1.1\r\n"
                     "Host: 127.0.0.1:8406\r\n"
                     "Connection: close\r\n";
    if (method == "POST") {
        req += "Content-Length: 0\r\n";
    }
    req += "\r\n";
    ::send(fd, req.constData(), static_cast<size_t>(req.size()), 0);
    QByteArray resp;
    char buf[4096];
    ssize_t n;
    while ((n = ::recv(fd, buf, sizeof(buf), 0)) > 0) {
        resp.append(buf, static_cast<qsizetype>(n));
    }
    ::close(fd);
    int idx = resp.indexOf("\r\n\r\n");
    if (idx < 0) return {};
    QJsonDocument doc = QJsonDocument::fromJson(resp.mid(idx + 4));
    return doc.isObject() ? doc.object() : QJsonObject{};
}

static void start_self_update_ui(QWidget* parent) {
    http_request_bridge("POST", "/api/update/start");

    auto* dlg = new QProgressDialog(
        QString::fromUtf8("Загрузка и установка обновления DeckyBird…"),
        QString::fromUtf8("Скрыть"),
        0, 100, parent
    );
    dlg->setWindowTitle(QString::fromUtf8("Обновление DeckyBird"));
    dlg->setWindowModality(Qt::WindowModal);
    dlg->setAutoClose(false);
    dlg->setAutoReset(false);
    dlg->setMinimumDuration(0);
    dlg->setValue(0);
    dlg->show();

    auto* timer = new QTimer(dlg);
    timer->setInterval(250);
    QObject::connect(timer, &QTimer::timeout, dlg, [dlg, timer]() {
        QJsonObject st;
        if (!read_update_state(st)) return;
        int pct = st.value(QStringLiteral("progress")).toInt(0);
        qint64 got = static_cast<qint64>(st.value(QStringLiteral("downloaded_bytes")).toDouble(0));
        qint64 tot = static_cast<qint64>(st.value(QStringLiteral("total_bytes")).toDouble(0));
        bool installed = st.value(QStringLiteral("installed")).toBool(false);
        bool downloading = st.value(QStringLiteral("downloading")).toBool(false);
        QString err = st.value(QStringLiteral("error")).toString();

        dlg->setValue(pct);
        if (tot > 0) {
            dlg->setLabelText(QString::fromUtf8("Загрузка обновления: %1% (%2 / %3 МБ)…")
                .arg(pct)
                .arg(got / (1024.0 * 1024.0), 0, 'f', 1)
                .arg(tot / (1024.0 * 1024.0), 0, 'f', 1));
        }

        if (installed) {
            timer->stop();
            QWidget* p = dlg->parentWidget();
            dlg->close();
            dlg->deleteLater();
            QMessageBox::information(
                p,
                QString::fromUtf8("Обновление DeckyBird"),
                QString::fromUtf8("Обновление успешно загружено и установлено.\nОно будет завершено при перезапуске браузера.")
            );
        } else if (!err.isEmpty() && !downloading) {
            timer->stop();
            QWidget* p = dlg->parentWidget();
            dlg->close();
            dlg->deleteLater();
            QMessageBox::warning(
                p,
                QString::fromUtf8("Ошибка обновления"),
                QString::fromUtf8("Не удалось загрузить обновление:\n%1").arg(err)
            );
        }
    });
    timer->start();
}

static void ensure_osk_poll_timer() {
    static bool started = false;
    if (started || is_gamescope_mode()) return;
    QCoreApplication* app = QCoreApplication::instance();
    if (!app) return;
    started = true;

    auto* timer = new QTimer(app);
    timer->setInterval(120);
    auto last_cmd = std::make_shared<QByteArray>();
    QObject::connect(timer, &QTimer::timeout, app, [last_cmd]() {
        QFile f(QStringLiteral("/dev/shm/deckybird_osk_cmd"));
        if (!f.open(QIODevice::ReadOnly)) return;
        QByteArray content = f.readAll().trimmed();
        if (content.isEmpty() || content == *last_cmd) return;
        *last_cmd = content;
        QInputMethod* im = QGuiApplication::inputMethod();
        if (!im) return;
        if (content.startsWith("show:")) {
            if (QWidget* fw = QApplication::focusWidget()) {
                if (is_web_content_view(fw)) {
                    fw->setAttribute(Qt::WA_InputMethodEnabled, true);
                }
            }
            im->update(Qt::ImEnabled | Qt::ImCursorRectangle);
            im->show();
        } else if (content.startsWith("hide:")) {
            im->hide();
        }
    });
    timer->start();
}

static void ensure_touch_scroll_installed() {
    static bool installed = false;
    if (installed) return;
    if (QCoreApplication* app = QCoreApplication::instance()) {
        installed = true;
        app->installEventFilter(new TouchScrollFilter(app));
    }
    ensure_osk_poll_timer();
}

static void hide_update_actions(QMenu* menu) {
    if (!menu) return;
    for (QAction* act : menu->actions()) {
        if (!act) continue;
        QString t = act->text().remove(QLatin1Char('&')).trimmed();
        if (t == QStringLiteral("Check for Updates…") ||
            t == QStringLiteral("Check for Updates...") ||
            t == QStringLiteral("Проверить обновления…") ||
            t == QStringLiteral("Simulate Available Update") ||
            t == QStringLiteral("Simulate Replaced Installation")) {
            act->setVisible(false);
            act->setEnabled(false);
        }
        if (QMenu* sub = act->menu()) {
            hide_update_actions(sub);
        }
    }
}

static void inject_ladybird_menu_actions(QMenu* menu) {
    if (!menu) return;
    if (menu->objectName() != QStringLiteral("LadybirdMenu")) return;
    if (menu->property("deckybird_ui_injected").toBool()) return;
    menu->setProperty("deckybird_ui_injected", true);

    QAction* anchor = nullptr;
    for (QAction* act : menu->actions()) {
        if (!act) continue;
        QString t = act->text();
        if (t.contains(QStringLiteral("Settings")) || t.contains(QStringLiteral("Настройки"))) {
            anchor = act;
            break;
        }
    }

    auto* sep = new QAction(menu);
    sep->setSeparator(true);

    auto* act_create_webapp = new QAction(QString::fromUtf8("Создать веб-приложение…"), menu);
    QObject::connect(menu, &QMenu::aboutToShow, menu, [menu, act_create_webapp]() {
        QString cur_url, cur_title;
        extract_current_page_info(menu->parentWidget(), cur_url, cur_title);
        act_create_webapp->setEnabled(!is_internal_browser_url(cur_url));
    });
    QObject::connect(act_create_webapp, &QAction::triggered, menu, [menu]() {
        QString cur_url, cur_title;
        extract_current_page_info(menu->parentWidget(), cur_url, cur_title);
        if (is_internal_browser_url(cur_url)) return;
        QUrl target(QStringLiteral("http://127.0.0.1:8406/webapps"));
        QUrlQuery q;
        q.addQueryItem(QStringLiteral("url"), cur_url);
        if (!cur_title.isEmpty()) {
            q.addQueryItem(QStringLiteral("title"), cur_title);
        }
        target.setQuery(q);
        open_deckybird_url(target.toString());
    });

    auto* act_webapps = new QAction(QString::fromUtf8("Веб-приложения"), menu);
    QObject::connect(act_webapps, &QAction::triggered, menu, []() {
        open_deckybird_url(QStringLiteral("http://127.0.0.1:8406/webapps?tab=list"));
    });

    auto* act_torrentbird = new QAction(QString::fromUtf8("TorrentBird"), menu);
    QObject::connect(act_torrentbird, &QAction::triggered, menu, []() {
        open_deckybird_url(QStringLiteral("http://127.0.0.1:8404/"));
    });

    auto* act_update = new QAction(QString::fromUtf8("Обновление доступно"), menu);
    act_update->setVisible(is_update_available());
    QObject::connect(menu, &QMenu::aboutToShow, menu, [act_update]() {
        act_update->setVisible(is_update_available());
    });
    QObject::connect(act_update, &QAction::triggered, menu, [menu]() {
        start_self_update_ui(menu->parentWidget() ? menu->parentWidget()->window() : QApplication::activeWindow());
    });

    if (anchor) {
        menu->insertAction(anchor, act_update);
        menu->insertAction(anchor, act_create_webapp);
        menu->insertAction(anchor, act_webapps);
        menu->insertAction(anchor, act_torrentbird);
        menu->insertAction(anchor, sep);
    } else {
        menu->addAction(sep);
        menu->addAction(act_update);
        menu->addAction(act_create_webapp);
        menu->addAction(act_webapps);
        menu->addAction(act_torrentbird);
    }
}

static bool is_google_translate_enabled() {
    QString state_path = QDir::homePath() + QStringLiteral("/.local/share/deckybird/extensions_state.json");
    QFile f(state_path);
    if (!f.open(QIODevice::ReadOnly)) return true;
    QJsonDocument doc = QJsonDocument::fromJson(f.readAll());
    if (!doc.isObject()) return true;
    QJsonObject builtins = doc.object().value(QStringLiteral("builtins")).toObject();
    if (!builtins.contains(QStringLiteral("google-translate"))) return true;
    return builtins.value(QStringLiteral("google-translate")).toObject().value(QStringLiteral("enabled")).toBool(true);
}

static bool is_page_context_menu(QMenu* menu) {
    if (!menu || menu->objectName() == QStringLiteral("LadybirdMenu")) return false;
    for (QAction* act : menu->actions()) {
        if (!act) continue;
        QString t = act->text().remove(QLatin1Char('&')).trimmed();
        if (t == QStringLiteral("View Page Source") ||
            t == QStringLiteral("Исходный код страницы") ||
            t == QStringLiteral("Inspect") ||
            t == QStringLiteral("Инструменты разработчика") ||
            t == QStringLiteral("Inspect Element") ||
            t == QStringLiteral("Исследовать элемент") ||
            t == QStringLiteral("Open Link in New Tab") ||
            t == QStringLiteral("Открыть ссылку в новой вкладке")) {
            return true;
        }
    }
    return false;
}

static void trigger_in_place_translate(const QString& cur_url) {
    QJsonObject obj;
    obj.insert(QStringLiteral("url"), cur_url);
    QByteArray body = QJsonDocument(obj).toJson(QJsonDocument::Compact);

    int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return;
    struct sockaddr_in addr {};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(8406);
    addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    if (::connect(fd, reinterpret_cast<struct sockaddr*>(&addr), sizeof(addr)) == 0) {
        QByteArray req = "POST /api/ext/translate_trigger HTTP/1.1\r\n"
                         "Host: 127.0.0.1:8406\r\n"
                         "Content-Type: application/json\r\n"
                         "Content-Length: " + QByteArray::number(body.size()) + "\r\n"
                         "Connection: close\r\n\r\n" + body;
        ::send(fd, req.constData(), static_cast<size_t>(req.size()), 0);
    }
    ::close(fd);
}

static void inject_page_context_menu_actions(QMenu* menu) {
    if (!is_page_context_menu(menu)) return;
    if (menu->property("deckybird_page_ctx_injected").toBool()) return;
    menu->setProperty("deckybird_page_ctx_injected", true);

    QString cur_url, cur_title;
    extract_current_page_info(menu->parentWidget(), cur_url, cur_title);

    bool has_translate = !(is_internal_browser_url(cur_url) || cur_url.isEmpty());
    bool has_update = is_update_available();
    if (!has_translate && !has_update) return;

    auto* sep = new QAction(menu);
    sep->setSeparator(true);
    menu->addAction(sep);

    if (has_translate) {
        auto* act_translate = new QAction(QStringLiteral("Translate"), menu);
        QObject::connect(act_translate, &QAction::triggered, menu, [cur_url]() {
            trigger_in_place_translate(cur_url);
        });
        menu->addAction(act_translate);
    }

    if (has_update) {
        auto* act_update = new QAction(QString::fromUtf8("Обновление доступно"), menu);
        QObject::connect(act_update, &QAction::triggered, menu, [menu]() {
            start_self_update_ui(menu->parentWidget() ? menu->parentWidget()->window() : QApplication::activeWindow());
        });
        menu->addAction(act_update);
    }
}

static void ensure_deckybird_desktop_file_name() {
    static bool done = false;
    if (done) return;
    done = true;

    if (is_webapp_mode()) {
        const char* webapp_id = std::getenv("DECKYBIRD_WEBAPP_ID");
        if (webapp_id && webapp_id[0] != '\0') {
            QGuiApplication::setDesktopFileName(QStringLiteral("deckybird-webapp-") + QString::fromUtf8(webapp_id));
            return;
        }
    }

    QString apps_mgr_desktop = QDir::homePath() + QStringLiteral("/.local/share/applications/deckybird.desktop");
    if (QFileInfo::exists(apps_mgr_desktop)) {
        QGuiApplication::setDesktopFileName(QStringLiteral("deckybird"));
    } else {
        QGuiApplication::setDesktopFileName(QStringLiteral("net.deckybird.DeckyBird"));
    }
}

extern "C" {

void _ZN7QWidget10setVisibleEb(void* self, bool visible) {
    using Fn = void (*)(void*, bool);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN7QWidget10setVisibleEb"));
    if (!orig) return;

    if (visible) {
        ensure_deckybird_desktop_file_name();
        ensure_touch_scroll_installed();
        if (self) {
            QWidget* w = reinterpret_cast<QWidget*>(self);
            if (is_web_content_view(w)) {
                if (!w->testAttribute(Qt::WA_AcceptTouchEvents)) {
                    w->setAttribute(Qt::WA_AcceptTouchEvents, true);
                }
                if (!is_gamescope_mode() && !w->testAttribute(Qt::WA_InputMethodEnabled)) {
                    w->setAttribute(Qt::WA_InputMethodEnabled, true);
                }
            }
        }
    }

    static thread_local bool in_hook = false;
    if (in_hook) {
        orig(self, visible);
        return;
    }

    if (visible && is_webapp_mode() && self) {
        QWidget* w = reinterpret_cast<QWidget*>(self);
        if (is_chrome_widget(w)) {
            in_hook = true;
            w->setMaximumHeight(0);
            orig(self, false);
            in_hook = false;
            return;
        }
        orig(self, true);
        if (auto* mw = qobject_cast<QMainWindow*>(w)) {
            if (mw->isWindow() && !mw->property("deckybird_webapp_init").toBool()) {
                mw->setProperty("deckybird_webapp_init", true);
                QPointer<QMainWindow> safe_mw(mw);
                QTimer::singleShot(100, mw, [safe_mw]() {
                    if (!safe_mw) return;
                    in_hook = true;
                    hide_webapp_chrome(safe_mw);
                    if (is_gamescope_mode() && !safe_mw->isFullScreen()) {
                        safe_mw->showFullScreen();
                    }
                    in_hook = false;
                });
            }
        }
        return;
    }
    orig(self, visible);
}

void _ZN5QMenu5popupERK6QPointP7QAction(void* self, const QPoint& p, void* atAction) {
    using Fn = void (*)(void*, const QPoint&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN5QMenu5popupERK6QPointP7QAction"));
    if (!orig) return;
    if (self && !is_webapp_mode()) {
        QMenu* m = reinterpret_cast<QMenu*>(self);
        hide_update_actions(m);
        inject_ladybird_menu_actions(m);
        inject_page_context_menu_actions(m);
    }
    orig(self, p, atAction);
}

QAction* _ZN5QMenu4execERK6QPointP7QAction(void* self, const QPoint& p, void* action) {
    using Fn = QAction* (*)(void*, const QPoint&, void*);
    static Fn orig = reinterpret_cast<Fn>(dlsym(RTLD_NEXT, "_ZN5QMenu4execERK6QPointP7QAction"));
    if (!orig) return nullptr;
    if (self && !is_webapp_mode()) {
        QMenu* m = reinterpret_cast<QMenu*>(self);
        hide_update_actions(m);
        inject_ladybird_menu_actions(m);
        inject_page_context_menu_actions(m);
    }
    return orig(self, p, action);
}

}
