# Руководство по обновлению и публикации DeckyBird

## Схема версионирования

Версия релиза всегда строится по шаблону:

```text
<версия_оригинала_Ladybird>.<номер_ревизии_DeckyBird>
```

Примеры:
- `2026.47.8.1` — первый релиз DeckyBird на базе Ladybird `2026.47.8`
- `2026.47.8.2` — обновление только наших модулей/настроек поверх той же версии `2026.47.8`
- `2026.48.0.1` — обновление до новой версии Ladybird `2026.48.0`

---

## Пошаговый процесс обновления

### 1. Скачать новую версию оригинального Ladybird
Перейдите в папку `Update/` и выполните:
```bash
cd Update
./download_original.sh
```
Скрипт очистит `Update/Original/`, получит актуальную версию с `https://download.ladybird.org/releases.json`, скачает пакет `ubuntu24.04_amd64.deb` (совместимый по GLIBC со SteamOS) и сохранит номер версии в `Update/Original/VERSION`.

*(При необходимости скачать конкретную версию: `./download_original.sh 2026.47.8`.)*

### 2. Наложить модули DeckyBird и собрать `DeckyBird.AppImage`
```bash
./Patch_setup.sh 1
```
*(Где `1` — номер нашей ревизии; если вы обновляете модули повторно на том же оригинале, укажите `2`, `3` и т.д.)*

> **Важно при пересборке `deckybird-ui-hook.so` и `deckybird-i18n.so`:** всегда компилируйте их с флагом **`-DQT_NO_VERSION_TAGGING`**, иначе `libQt6Core.so.6` внутри AppImage (Ubuntu 24.04) откажется загружать хуки из-за отсутствующего тега `Qt_6.12` (или другой версии Qt с хоста). Скрипт `scripts/build-appimage.sh` теперь автоматически проверяет `.so` через `readelf -V` и прерывает сборку при обнаружении `Qt_6.x`.

Скрипт:
1. Берёт оригинал из `Update/Original/`.
2. Подкладывает модули из `modules/` (`controller`, `torrent`, `certs`, `decky-bridge`, `i18n`, `startpage`, `defaults`) и оверлей из `overlay/` (`AppRun`, `.desktop`, логотип).
3. Упаковывает готовый `Update/DeckyBird/DeckyBird.AppImage` и записывает итоговую версию в `Update/DeckyBird/VERSION`.

### 3. Проверить перед публикацией
Рекомендуется перед публикацией проверить собранный образ на Steam Deck или локально:
- запуск стартовой страницы, адаптивная тема и логотипы;
- работа `deckyloader.ru` (инъекция моста, установка/удаление плагинов);
- работа TorrentWolf (`http://127.0.0.1:8404`);
- управление с геймпада (стики, трекпад, `L1/R1`, `B/X/Y`, `L2/R2`).

---

## Публикация релиза

Исходный код модулей и скриптов хранится в трёх репозиториях (папка `ForSteamUI/` и бинарники в Git не коммитятся):
- **GitHub:** `https://github.com/Kowalski-coder/DeckyBird`
- **MosHub:** `https://hub.mos.ru/Kowalski-coder/DeckyBird`
- **ALT Linux Space:** `https://altlinux.space/kowalski.coder/DeckyBird` (источник обновлений для ALT Game Station)

### 1. Отправка изменений кода
```bash
VER="$(cat Update/DeckyBird/VERSION)"
git add .
git commit -m "Update to $VER"
git tag "$VER"
git push origin master --tags
git push moshub master --tags
git push altspace master --tags
```

### 2. Публикация релиза с `DeckyBird.AppImage`
- **GitHub (через `gh` CLI):**
  ```bash
  VER="$(cat Update/DeckyBird/VERSION)"
  gh release create "$VER" Update/DeckyBird/DeckyBird.AppImage \
    --repo Kowalski-coder/DeckyBird \
    --title "DeckyBird $VER" \
    --notes "Релиз DeckyBird $VER на базе Ladybird $(cat Update/Original/VERSION)"
  ```
- **MosHub (GitLab Releases API):**
  1. Загрузить `Update/DeckyBird/DeckyBird.AppImage` как Generic Package в реестр пакетов проекта (`/api/v4/projects/<id>/packages/generic/DeckyBird/<VER>/DeckyBird.AppImage`).
  2. Создать тег и релиз через `/api/v4/projects/<id>/releases`, прикрепив ссылку на загруженный пакет.
- **ALT Linux Space (Forgejo API, `curl` + `python3`):**
  Токен `ALT_SPACE_TOKEN` хранится локально в `/home/viktor/Documents/GitFlic-Tokens.md`.
  ```bash
  VER="$(cat Update/DeckyBird/VERSION)"
  ORIG_VER="$(cat Update/Original/VERSION)"
  REL_ID="$(curl -fsS -X POST "https://altlinux.space/api/v1/repos/kowalski.coder/DeckyBird/releases" \
    -H "Authorization: token $ALT_SPACE_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"tag_name\":\"$VER\",\"name\":\"DeckyBird $VER\",\"body\":\"Релиз DeckyBird $VER на базе Ladybird $ORIG_VER\",\"draft\":false,\"prerelease\":false}" \
    | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])")"
  curl -fsS -X POST "https://altlinux.space/api/v1/repos/kowalski.coder/DeckyBird/releases/${REL_ID}/assets?name=DeckyBird.AppImage" \
    -H "Authorization: token $ALT_SPACE_TOKEN" \
    -F "attachment=@Update/DeckyBird/DeckyBird.AppImage"
  ```
  После публикации релиза на `altlinux.space` workflow `.forgejo/workflows/build-deckybird.yml` в `decky/alt-game-station` автоматически соберёт `deckybird-<VER>-alt1.x86_64.rpm` и выложит его в `alt-game-station.repo` (по расписанию каждые 6 часов или сразу при ручном запуске в разделе **Actions**).
