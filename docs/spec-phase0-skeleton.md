# Спецификация: Нулевая фаза — walking skeleton до звука

**Проект:** YaMusic Lite
**Фаза:** 0 (закладка проекта + вертикальный срез)
**Дата:** 2026-06-11
**Статус:** Approved (дизайн одобрен), готова к плану реализации
**Связано с:** [`prd-yandex-music-lite-v1.md`](prd-yandex-music-lite-v1.md)

---

## 1. Цель

Получить запускаемый из терминала `.app`, в котором проходит **полный вертикальный срез самого рискованного пути**:

> вход через WebView → токен в Keychain → запрос «Моей волны» → проигрывание одного трека через AVFoundation.

Если срез работает — сняты все ключевые технические риски (нативный стек + неофициальный API + получение играбельной ссылки + воспроизведение), и дальнейшие фазы наращивают функции без архитектурных сюрпризов.

Это **не** полноценный плеер. Это доказательство, что выбранный путь реализуем нативно, плюс правильно заложенная структура проекта.

---

## 2. Ключевые решения

| Решение | Выбор | Обоснование |
|---|---|---|
| Сборка | **XcodeGen + xcodebuild** | `project.yml` (текст, git-дружелюбный) → `.xcodeproj` (генерируется, не коммитится) → `xcodebuild`. Xcode не открывается. Корректный `.app`-бандл с Info.plist/entitlements/подписью из коробки — в отличие от чистого SPM |
| Запуск | **`./run.sh` + `.vscode/tasks.json`** | Сборка и запуск одной командой из терминала/VS Code. Xcode не нужен |
| Подпись | **Ad-hoc («Sign to Run Locally»)** | Локальный запуск без платного Apple Developer аккаунта. `CODE_SIGN_IDENTITY = "-"` |
| Sandbox | **Выключен** | Для личного запуска проще: сетевые запросы и Keychain работают без sandbox-entitlements. App Sandbox/Hardened Runtime — вне фазы 0 |
| Таргет | **macOS 15**, Swift 6.2, SwiftUI App-lifecycle | Машина — 15.6.1, личная, единственная. Нижний порог держать незачем |
| Редактор | **VS Code** + Swift LSP (sourcekit-lsp) | Подсветка/автодополнение без Xcode |

---

## 3. Структура проекта (фаза 0)

```
project.yml                  — описание проекта для XcodeGen
run.sh                       — генерация → сборка → запуск
.vscode/tasks.json           — задача Run внутри VS Code
Sources/
  App/
    YaMusicApp.swift         — @main, WindowGroup, корневое состояние
    RootView.swift           — экран: состояния «не авторизован / авторизован / играет»
  Auth/
    AuthService.swift        — оркестрация входа, чтение/запись токена
    LoginWebView.swift       — WKWebView, перехват redirect с access_token
    KeychainStore.swift      — обёртка над Security (generic password)
  Api/
    YandexMusicClient.swift  — URLSession-клиент, заголовки, эндпоинты
    TrackResolver.swift      — download-info → подпись get-mp3 URL (изолированно)
    Models.swift             — Decodable-модели ответов (минимум полей)
  Player/
    AudioPlayer.swift        — обёртка над AVPlayer: играть URL
Resources/
  Info.plist                 — ключи бандла
  YaMusic.entitlements       — entitlements (минимальные)
```

Полная архитектура из PRD (`PlaybackController`, `NowPlayingBridge`, плейлисты, поиск) **наращивается в следующих фазах**, не здесь.

---

## 4. Технические детали

### 4.1 Авторизация
- OAuth implicit-flow, `client_id` официального клиента Яндекс Музыки: `23cabbbdc6cd418abb4b39c32c41195d`.
- URL входа: `https://oauth.yandex.ru/authorize?response_type=token&client_id=<client_id>`.
- Вход показывается в `WKWebView`. После успешного входа Яндекс редиректит на адрес с `#access_token=<token>` во фрагменте — перехватываем в `WKNavigationDelegate`/`decidePolicyFor`, извлекаем токен регуляркой.
- Cookie-сессия хранится в **persistent** `WKWebsiteDataStore.default()`, чтобы повторный вход (при истечении токена) не требовал пароля.
- Токен сохраняется в Keychain (`KeychainStore`, generic password, service = bundle id, account = `oauth-token`).
- При старте: если токен есть в Keychain — сразу считаем авторизованным и проверяем статус; иначе показываем кнопку «Войти».

### 4.2 Сетевой клиент
- База: `https://api.music.yandex.net`.
- Заголовки на каждый запрос:
  - `Authorization: OAuth <token>`
  - `X-Yandex-Music-Client: YandexMusicAndroid/<версия>` (имитация официального клиента)
  - `User-Agent: <значение клиента>`
- Транспорт: `URLSession` + `async/await`, ответы — `Decodable`.
- Эндпоинты фазы 0:
  - `GET /account/status` → имя пользователя, наличие Плюса.
  - `GET /rotor/station/user:onyourwave/tracks?settings2=true` → очередь треков волны (`sequence[].track`).
  - `POST /rotor/station/user:onyourwave/feedback` → минимально `radioStarted` и `trackStarted` (чтобы волна корректно засчитала старт). Полный набор feedback — в следующих фазах.
  - `GET /tracks/{trackId}/download-info` → варианты загрузки.

### 4.3 Получение играбельной ссылки (`TrackResolver`) — главный риск
Портируется подтверждённый PoC-алгоритм (тот, что вернул рабочий `get-mp3`-URL):
1. `GET /tracks/{id}/download-info` → выбрать вариант mp3 с максимальным битрейтом, взять его `downloadInfoUrl`.
2. `GET <downloadInfoUrl>` → XML с полями `host`, `path`, `ts`, `region`, `s`.
3. Подпись: `sign = md5("XGRlBW9FXlekgbPrRHuSiA" + path[1:] + s)`.
4. Прямой URL: `https://{host}/get-mp3/{sign}/{ts}{path}`.

Модуль изолирован: если Яндекс переведёт доставку на подписанную/шифрованную схему, чинится только `TrackResolver`, не затрагивая остальное.

### 4.4 Воспроизведение (`AudioPlayer`)
- `AVPlayer` + `AVPlayerItem`. Если потребуются заголовки (например `User-Agent`) для доступа к `get-mp3`-ссылке — использовать `AVURLAsset(url:options:["AVURLAssetHTTPHeaderFieldsKey": headers])`.
- В фазе 0 достаточно: запустить воспроизведение, остановить. Seek/громкость/очередь — следующие фазы.

### 4.5 UI (минимум)
Одно окно, три визуальных состояния:
- **Не авторизован:** кнопка «Войти» → открывает `LoginWebView`.
- **Авторизован:** имя аккаунта + признак Плюса + кнопка «Играть волну».
- **Играет:** обложка (если просто — название/исполнитель текстом), название трека, исполнитель, кнопка стоп.

Состояние — `@Observable`/`ObservableObject` модель, без сложной навигации.

### 4.6 Сборка и запуск
- `project.yml`: один app-таргет, фреймворки SwiftUI, WebKit, AVFoundation, Security; deployment target macOS 15; `CODE_SIGN_IDENTITY = "-"`, `CODE_SIGNING_REQUIRED = NO`.
- `run.sh`: `xcodegen generate` → `xcodebuild -project … -scheme … -configuration Debug -derivedDataPath build build` → `open build/.../YaMusic.app` (или прямой запуск бинаря).
- `.vscode/tasks.json`: задача «Run» вызывает `./run.sh`.
- `.gitignore` дополняется: `*.xcodeproj/`, `build/`, `DerivedData/`.

---

## 5. Acceptance Criteria (проверяемо на маке)

- [ ] AC-0.1: `./run.sh` из чистого состояния (без `.xcodeproj`) генерирует проект, собирает без ошибок и открывает окно приложения.
- [ ] AC-0.2: В неавторизованном состоянии видна кнопка «Войти»; нажатие открывает страницу входа Яндекса в окне приложения.
- [ ] AC-0.3: После успешного входа окно показывает имя аккаунта и факт активного Плюса; токен сохранён в Keychain.
- [ ] AC-0.4: Повторный `./run.sh` открывает приложение **сразу авторизованным**, без повторного входа.
- [ ] AC-0.5: Нажатие «Играть волну» запрашивает станцию `onyourwave`, и из динамиков **слышен звук** одного трека.
- [ ] AC-0.6: На экране во время воспроизведения видны название и исполнитель играющего трека.
- [ ] AC-0.7: Приложение не падает при типичных ошибках (нет сети, истёкший токен) — показывает понятное сообщение.

---

## 6. Out of Scope (фаза 0)

Переносится в следующие фазы:
- Полный плеер: next/prev, seek, громкость, прогресс-бар.
- Лайк/дизлайк, полный набор rotor-feedback (trackFinished/skip/like/dislike).
- Плейлист «Нравится», поиск.
- Буфер/предзагрузка следующего трека (в фазе 0 — один трек).
- Системная интеграция (медиа-клавиши, Now Playing).
- Фоновое воспроизведение при закрытии окна, меню-бар.
- Красивое оформление, тёмная тема-полировка, анимации.
- App Sandbox, Hardened Runtime, нотаризация.

---

## 7. Риски фазы 0

| Риск | Митигация |
|---|---|
| `TrackResolver`: алгоритм подписи устарел / нужен другой метод доставки | Сверять с поведением PoC (Python вернул рабочий URL); при провале — исследовать актуальный метод, изоляция ограничивает зону правок |
| AVPlayer не проигрывает `get-mp3`-ссылку без нужных заголовков | Передать заголовки клиента через `AVURLAsset` options |
| Ad-hoc подпись → диалог доступа к Keychain после пересборок | Допустимо для личного использования; при необходимости — самоподписанный сертификат (отдельная задача) |
| Заголовки API (`X-Yandex-Music-Client`/User-Agent) отличаются → 401/403 | Воспроизвести значения, которые шлёт рабочий клиент/библиотека |
| Несовместимость Swift 6 strict concurrency с быстрым прототипом | При необходимости точечно ослабить concurrency-проверки в фазе 0, ужесточить позже |

---

## 8. Definition of Done фазы 0

Все Acceptance Criteria (§5) выполнены и проверены пользователем на его маке запуском `./run.sh`. После этого фаза закрывается, и работа переходит к плану первой функциональной фазы (полный плеер волны).
