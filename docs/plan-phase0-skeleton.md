# Phase 0 — Walking Skeleton Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Запускаемый из терминала macOS-`.app`, проходящий полный вертикальный срез: вход через WebView → токен в Keychain → «Моя волна» → проигрывание одного трека через AVFoundation.

**Architecture:** SwiftUI App-lifecycle, слой за слоем разделён на изолированные файлы (Auth / Api / Player / App). Чистые алгоритмические единицы (извлечение токена, подпись get-mp3 URL, парсинг XML, декодирование моделей) покрыты unit-тестами (Swift Testing). Сеть, Keychain, WebView и воспроизведение проверяются вручную через Acceptance Criteria запуском `./run.sh`.

**Tech Stack:** Swift 6.2, SwiftUI, WebKit (WKWebView), AVFoundation, CryptoKit (Insecure.MD5), Security (Keychain), URLSession async/await. Сборка: XcodeGen (`project.yml`) + `xcodebuild`, без открытия Xcode. Тесты: Swift Testing через `xcodebuild test`.

**Связано с:** [`spec-phase0-skeleton.md`](spec-phase0-skeleton.md), [`prd-yandex-music-lite-v1.md`](prd-yandex-music-lite-v1.md)

**Конвенции:**
- Bundle id: `ru.ifonin.yamusic`, имя продукта `YaMusic`.
- Каждая задача = один коммит = один GitHub issue.
- Сообщения коммитов на русском, с префиксом типа (`feat:`, `test:`, `chore:`).

---

## File Structure

| Файл | Ответственность |
|---|---|
| `project.yml` | Описание проекта для XcodeGen (app-таргет + unit-test-таргет, схема) |
| `run.sh` | Генерация проекта → сборка → запуск `.app` |
| `test.sh` | Генерация проекта → прогон unit-тестов |
| `.vscode/tasks.json` | Задачи Run/Test внутри VS Code |
| `Sources/App/YaMusicApp.swift` | `@main`, `WindowGroup`, корневой `AppState` |
| `Sources/App/RootView.swift` | Экран: состояния «не авторизован / авторизован / играет» |
| `Sources/App/AppState.swift` | `@Observable` состояние приложения, оркестрация сценариев |
| `Sources/Auth/TokenExtractor.swift` | Чистая функция: вытащить `access_token` из redirect-URL |
| `Sources/Auth/KeychainStore.swift` | Обёртка над Security: generic password get/set/delete |
| `Sources/Auth/AuthService.swift` | Чтение/запись токена, признак «авторизован» |
| `Sources/Auth/LoginWebView.swift` | `WKWebView`-обёртка для SwiftUI, перехват redirect |
| `Sources/Api/Models.swift` | Decodable-модели ответов API |
| `Sources/Api/YandexMusicClient.swift` | URLSession-клиент: заголовки, account/wave/download-info |
| `Sources/Api/TrackSigner.swift` | Чистая функция: подпись и сборка get-mp3 URL |
| `Sources/Api/DownloadInfoXML.swift` | Чистая функция: парсинг XML download-info |
| `Sources/Api/TrackResolver.swift` | Оркестрация: trackId → играбельный URL |
| `Sources/Player/AudioPlayer.swift` | Обёртка над AVPlayer: играть/остановить URL |
| `Tests/TokenExtractorTests.swift` | Тесты извлечения токена |
| `Tests/TrackSignerTests.swift` | Тесты подписи (golden value) |
| `Tests/DownloadInfoXMLTests.swift` | Тесты парсинга XML |
| `Tests/ModelsTests.swift` | Тесты декодирования JSON-моделей |

---

## Task 1: Каркас сборки + пустое окно + тест-таргет

**Files:**
- Create: `project.yml`
- Create: `run.sh`
- Create: `test.sh`
- Create: `.vscode/tasks.json`
- Create: `Sources/App/YaMusicApp.swift`
- Create: `Sources/App/RootView.swift`
- Create: `Tests/SmokeTests.swift`

- [ ] **Step 1: Создать `project.yml`**

```yaml
name: YaMusic
options:
  bundleIdPrefix: ru.ifonin
  deploymentTarget:
    macOS: "15.0"
  createIntermediateGroups: true
settings:
  base:
    SWIFT_VERSION: "6.0"
    MARKETING_VERSION: "0.1.0"
    CURRENT_PROJECT_VERSION: "1"
    CODE_SIGN_IDENTITY: "-"
    CODE_SIGNING_REQUIRED: "NO"
    CODE_SIGNING_ALLOWED: "YES"
    ENABLE_HARDENED_RUNTIME: "NO"
targets:
  YaMusic:
    type: application
    platform: macOS
    sources:
      - Sources
    info:
      path: Generated/Info.plist
      properties:
        CFBundleName: YaMusic
        CFBundleDisplayName: YaMusic Lite
        LSMinimumSystemVersion: "15.0"
        NSHighResolutionCapable: true
        LSApplicationCategoryType: public.app-category.music
    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: ru.ifonin.yamusic
  YaMusicTests:
    type: bundle.unit-test
    platform: macOS
    sources:
      - Tests
    settings:
      base:
        PRODUCT_BUNDLE_IDENTIFIER: ru.ifonin.yamusic.tests
schemes:
  YaMusic:
    build:
      targets:
        YaMusic: all
        YaMusicTests: [test]
    run:
      config: Debug
    test:
      config: Debug
      targets:
        - YaMusicTests
```

- [ ] **Step 2: Создать `Sources/App/YaMusicApp.swift`**

```swift
import SwiftUI

@main
struct YaMusicApp: App {
    var body: some Scene {
        WindowGroup {
            RootView()
                .frame(minWidth: 420, minHeight: 320)
        }
        .windowResizability(.contentMinSize)
    }
}
```

- [ ] **Step 3: Создать `Sources/App/RootView.swift` (заглушка)**

```swift
import SwiftUI

struct RootView: View {
    var body: some View {
        VStack(spacing: 12) {
            Image(systemName: "waveform")
                .font(.system(size: 48))
                .foregroundStyle(.tint)
            Text("YaMusic Lite")
                .font(.title2.weight(.semibold))
            Text("Phase 0 — skeleton")
                .foregroundStyle(.secondary)
        }
        .padding(40)
    }
}
```

- [ ] **Step 4: Создать `Tests/SmokeTests.swift`**

```swift
import Testing

@Test func smoke() {
    #expect(1 + 1 == 2)
}
```

- [ ] **Step 5: Создать `run.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v xcodegen >/dev/null 2>&1; then
  echo "xcodegen не найден. Установи: brew install xcodegen" >&2
  exit 1
fi

xcodegen generate
xcodebuild \
  -project YaMusic.xcodeproj \
  -scheme YaMusic \
  -configuration Debug \
  -derivedDataPath build \
  -quiet \
  build

APP="build/Build/Products/Debug/YaMusic.app"
echo "Запускаю $APP"
open "$APP"
```

- [ ] **Step 6: Создать `test.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

xcodegen generate
xcodebuild \
  -project YaMusic.xcodeproj \
  -scheme YaMusic \
  -configuration Debug \
  -derivedDataPath build \
  test
```

- [ ] **Step 7: Создать `.vscode/tasks.json`**

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Run",
      "type": "shell",
      "command": "./run.sh",
      "group": { "kind": "build", "isDefault": true },
      "problemMatcher": []
    },
    {
      "label": "Test",
      "type": "shell",
      "command": "./test.sh",
      "group": { "kind": "test", "isDefault": true },
      "problemMatcher": []
    }
  ]
}
```

- [ ] **Step 8: Сделать скрипты исполняемыми и собрать**

Run:
```bash
chmod +x run.sh test.sh
./run.sh
```
Expected: XcodeGen генерирует `YaMusic.xcodeproj`, `xcodebuild` завершается `** BUILD SUCCEEDED **`, открывается окно с надписью «YaMusic Lite». (Проверяет AC-0.1.)

- [ ] **Step 9: Прогнать unit-тесты**

Run: `./test.sh`
Expected: `** TEST SUCCEEDED **`, smoke-тест проходит.

- [ ] **Step 10: Commit**

```bash
git add project.yml run.sh test.sh .vscode Sources Tests
git commit -m "feat: каркас проекта — XcodeGen, run/test скрипты, пустое окно"
```

---

## Task 2: TokenExtractor — извлечение токена из redirect-URL

**Files:**
- Create: `Sources/Auth/TokenExtractor.swift`
- Test: `Tests/TokenExtractorTests.swift`

- [ ] **Step 1: Написать падающий тест `Tests/TokenExtractorTests.swift`**

```swift
import Testing
@testable import YaMusic

@Test func extractsTokenFromFragment() {
    let url = "https://music.yandex.ru/#access_token=AQAA123abc.def-ghi_jkl&token_type=bearer&expires_in=31536000"
    #expect(TokenExtractor.accessToken(from: url) == "AQAA123abc.def-ghi_jkl")
}

@Test func returnsNilWhenNoToken() {
    #expect(TokenExtractor.accessToken(from: "https://oauth.yandex.ru/#error=access_denied") == nil)
}

@Test func stopsAtAmpersand() {
    #expect(TokenExtractor.accessToken(from: "x#access_token=abc123&state=y") == "abc123")
}
```

- [ ] **Step 2: Запустить тест — убедиться, что падает**

Run: `./test.sh`
Expected: FAIL — `TokenExtractor` не определён (ошибка компиляции теста).

- [ ] **Step 3: Реализовать `Sources/Auth/TokenExtractor.swift`**

```swift
import Foundation

/// Извлекает OAuth access_token из redirect-URL (фрагмента) после входа.
enum TokenExtractor {
    static func accessToken(from url: String) -> String? {
        guard let range = url.range(of: "access_token=") else { return nil }
        let tail = url[range.upperBound...]
        let token = tail.prefix { ch in
            ch.isLetter || ch.isNumber || ch == "." || ch == "-" || ch == "_"
        }
        return token.isEmpty ? nil : String(token)
    }
}
```

- [ ] **Step 4: Запустить тест — убедиться, что проходит**

Run: `./test.sh`
Expected: PASS — три теста зелёные.

- [ ] **Step 5: Commit**

```bash
git add Sources/Auth/TokenExtractor.swift Tests/TokenExtractorTests.swift
git commit -m "feat: TokenExtractor — извлечение access_token из redirect-URL"
```

---

## Task 3: KeychainStore — хранение токена в Keychain

**Files:**
- Create: `Sources/Auth/KeychainStore.swift`
- Test: `Tests/KeychainStoreTests.swift`

- [ ] **Step 1: Написать тест `Tests/KeychainStoreTests.swift`**

Тест использует уникальный service на каждый прогон, чтобы не конфликтовать с реальным токеном.

```swift
import Testing
@testable import YaMusic

@Test func roundTripsValue() {
    let store = KeychainStore(service: "ru.ifonin.yamusic.test.\(UInt64.random(in: 0...UInt64.max))")
    let account = "oauth-token"
    defer { store.delete(account: account) }

    try? store.set("secret-123", account: account)
    #expect(store.get(account: account) == "secret-123")
}

@Test func overwritesExistingValue() {
    let store = KeychainStore(service: "ru.ifonin.yamusic.test.\(UInt64.random(in: 0...UInt64.max))")
    let account = "oauth-token"
    defer { store.delete(account: account) }

    try? store.set("old", account: account)
    try? store.set("new", account: account)
    #expect(store.get(account: account) == "new")
}

@Test func returnsNilAfterDelete() {
    let store = KeychainStore(service: "ru.ifonin.yamusic.test.\(UInt64.random(in: 0...UInt64.max))")
    let account = "oauth-token"
    try? store.set("x", account: account)
    store.delete(account: account)
    #expect(store.get(account: account) == nil)
}
```

- [ ] **Step 2: Запустить тест — убедиться, что падает**

Run: `./test.sh`
Expected: FAIL — `KeychainStore` не определён.

- [ ] **Step 3: Реализовать `Sources/Auth/KeychainStore.swift`**

```swift
import Foundation
import Security

/// Обёртка над Keychain Services (generic password).
struct KeychainStore {
    let service: String

    enum KeychainError: Error { case unexpectedStatus(OSStatus) }

    func set(_ value: String, account: String) throws {
        let base: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: account,
        ]
        SecItemDelete(base as CFDictionary)

        var add = base
        add[kSecValueData as String] = Data(value.utf8)
        let status = SecItemAdd(add as CFDictionary, nil)
        guard status == errSecSuccess else { throw KeychainError.unexpectedStatus(status) }
    }

    func get(account: String) -> String? {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: account,
            kSecReturnData as String: true,
            kSecMatchLimit as String: kSecMatchLimitOne,
        ]
        var item: CFTypeRef?
        let status = SecItemCopyMatching(query as CFDictionary, &item)
        guard status == errSecSuccess,
              let data = item as? Data,
              let value = String(data: data, encoding: .utf8) else { return nil }
        return value
    }

    func delete(account: String) {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: account,
        ]
        SecItemDelete(query as CFDictionary)
    }
}
```

- [ ] **Step 4: Запустить тест — убедиться, что проходит**

Run: `./test.sh`
Expected: PASS. Если macOS покажет диалог доступа к Keychain — разрешить (ad-hoc подпись, ожидаемо для локального запуска; см. риски в спеке).

- [ ] **Step 5: Commit**

```bash
git add Sources/Auth/KeychainStore.swift Tests/KeychainStoreTests.swift
git commit -m "feat: KeychainStore — хранение токена в Keychain"
```

---

## Task 4: TrackSigner — подпись get-mp3 URL (ядро риска)

**Files:**
- Create: `Sources/Api/TrackSigner.swift`
- Test: `Tests/TrackSignerTests.swift`

Golden-значение вычислено и сверено заранее (`md5` + `python3`): для `path=/abc/def.mp3`, `s=abcd1234`, соль `XGRlBW9FXlekgbPrRHuSiA` подпись = `edd2b7895a21e02659171103e425fce4`.

- [ ] **Step 1: Написать тест `Tests/TrackSignerTests.swift`**

```swift
import Testing
@testable import YaMusic

@Test func buildsSignedDirectLink() {
    let url = TrackSigner.directLink(
        host: "s1.example.net",
        path: "/abc/def.mp3",
        ts: "1700000000",
        s: "abcd1234"
    )
    #expect(url == "https://s1.example.net/get-mp3/edd2b7895a21e02659171103e425fce4/1700000000/abc/def.mp3")
}
```

- [ ] **Step 2: Запустить тест — убедиться, что падает**

Run: `./test.sh`
Expected: FAIL — `TrackSigner` не определён.

- [ ] **Step 3: Реализовать `Sources/Api/TrackSigner.swift`**

```swift
import Foundation
import CryptoKit

/// Сборка играбельной get-mp3 ссылки из полей download-info.
/// Алгоритм портирован из подтверждённого PoC: sign = md5(salt + path[1:] + s).
enum TrackSigner {
    static let salt = "XGRlBW9FXlekgbPrRHuSiA"

    static func directLink(host: String, path: String, ts: String, s: String) -> String {
        let toSign = salt + String(path.dropFirst()) + s
        let digest = Insecure.MD5.hash(data: Data(toSign.utf8))
        let sign = digest.map { String(format: "%02x", $0) }.joined()
        return "https://\(host)/get-mp3/\(sign)/\(ts)\(path)"
    }
}
```

- [ ] **Step 4: Запустить тест — убедиться, что проходит**

Run: `./test.sh`
Expected: PASS — подпись совпадает с golden-значением.

- [ ] **Step 5: Commit**

```bash
git add Sources/Api/TrackSigner.swift Tests/TrackSignerTests.swift
git commit -m "feat: TrackSigner — md5-подпись и сборка get-mp3 URL"
```

---

## Task 5: DownloadInfoXML — парсинг XML download-info

**Files:**
- Create: `Sources/Api/DownloadInfoXML.swift`
- Test: `Tests/DownloadInfoXMLTests.swift`

- [ ] **Step 1: Написать тест `Tests/DownloadInfoXMLTests.swift`**

```swift
import Testing
@testable import YaMusic

@Test func parsesAllFields() {
    let xml = """
    <?xml version="1.0" encoding="utf-8"?>
    <download-info><host>s1.example.net</host><path>/abc/def.mp3</path><ts>1700000000</ts><region>225</region><s>abcd1234</s></download-info>
    """
    let parsed = DownloadInfoXML.parse(xml)
    #expect(parsed?.host == "s1.example.net")
    #expect(parsed?.path == "/abc/def.mp3")
    #expect(parsed?.ts == "1700000000")
    #expect(parsed?.s == "abcd1234")
}

@Test func returnsNilOnMissingField() {
    #expect(DownloadInfoXML.parse("<download-info><host>x</host></download-info>") == nil)
}
```

- [ ] **Step 2: Запустить тест — убедиться, что падает**

Run: `./test.sh`
Expected: FAIL — `DownloadInfoXML` не определён.

- [ ] **Step 3: Реализовать `Sources/Api/DownloadInfoXML.swift`**

```swift
import Foundation

/// Разбор XML-ответа download-info URL: <host>, <path>, <ts>, <s>.
struct DownloadInfoXML: Equatable {
    let host: String
    let path: String
    let ts: String
    let s: String

    static func parse(_ xml: String) -> DownloadInfoXML? {
        func field(_ name: String) -> String? {
            guard let open = xml.range(of: "<\(name)>"),
                  let close = xml.range(of: "</\(name)>"),
                  open.upperBound <= close.lowerBound else { return nil }
            return String(xml[open.upperBound..<close.lowerBound])
        }
        guard let host = field("host"),
              let path = field("path"),
              let ts = field("ts"),
              let s = field("s") else { return nil }
        return DownloadInfoXML(host: host, path: path, ts: ts, s: s)
    }
}
```

- [ ] **Step 4: Запустить тест — убедиться, что проходит**

Run: `./test.sh`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add Sources/Api/DownloadInfoXML.swift Tests/DownloadInfoXMLTests.swift
git commit -m "feat: DownloadInfoXML — парсинг XML download-info"
```

---

## Task 6: Models — декодирование ответов API

**Files:**
- Create: `Sources/Api/Models.swift`
- Test: `Tests/ModelsTests.swift`

- [ ] **Step 1: Написать тест `Tests/ModelsTests.swift`**

```swift
import Testing
import Foundation
@testable import YaMusic

@Test func decodesAccountStatus() throws {
    let json = #"{"result":{"account":{"displayName":"Igor","login":"igor.fonin0"},"plus":{"hasPlus":true}}}"#
    let resp = try JSONDecoder().decode(AccountStatusResponse.self, from: Data(json.utf8))
    #expect(resp.result.account.displayName == "Igor")
    #expect(resp.result.plus?.hasPlus == true)
}

@Test func decodesWaveTracks() throws {
    let json = #"{"result":{"sequence":[{"track":{"id":"131509296","title":"SHOCK TO THE SYSTEM","artists":[{"name":"Daughtry"}]}}]}}"#
    let resp = try JSONDecoder().decode(StationTracksResponse.self, from: Data(json.utf8))
    #expect(resp.result.sequence.first?.track.id == "131509296")
    #expect(resp.result.sequence.first?.track.artists.first?.name == "Daughtry")
}

@Test func decodesDownloadInfo() throws {
    let json = #"{"result":[{"codec":"mp3","bitrateInKbps":320,"downloadInfoUrl":"https://x/di"}]}"#
    let resp = try JSONDecoder().decode(DownloadInfoResponse.self, from: Data(json.utf8))
    #expect(resp.result.first?.bitrateInKbps == 320)
    #expect(resp.result.first?.downloadInfoUrl == "https://x/di")
}
```

- [ ] **Step 2: Запустить тест — убедиться, что падает**

Run: `./test.sh`
Expected: FAIL — модели не определены.

- [ ] **Step 3: Реализовать `Sources/Api/Models.swift`**

```swift
import Foundation

struct AccountStatusResponse: Decodable {
    let result: Result
    struct Result: Decodable {
        let account: Account
        let plus: Plus?
    }
    struct Account: Decodable {
        let displayName: String?
        let login: String?
    }
    struct Plus: Decodable {
        let hasPlus: Bool?
    }
}

struct StationTracksResponse: Decodable {
    let result: Result
    struct Result: Decodable {
        let sequence: [SequenceItem]
    }
    struct SequenceItem: Decodable {
        let track: Track
    }
}

struct Track: Decodable {
    let id: String
    let title: String
    let artists: [Artist]
    struct Artist: Decodable {
        let name: String
    }
    var artistNames: String { artists.map(\.name).joined(separator: ", ") }
}

struct DownloadInfoResponse: Decodable {
    let result: [DownloadInfo]
}

struct DownloadInfo: Decodable {
    let codec: String
    let bitrateInKbps: Int
    let downloadInfoUrl: String
}
```

- [ ] **Step 4: Запустить тест — убедиться, что проходит**

Run: `./test.sh`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add Sources/Api/Models.swift Tests/ModelsTests.swift
git commit -m "feat: Decodable-модели account/wave/download-info"
```

---

## Task 7: YandexMusicClient — сетевой слой

**Files:**
- Create: `Sources/Api/YandexMusicClient.swift`

Сетевые вызовы к живому API не покрываются unit-тестами (зависят от токена и сети) — проверяются интеграционно в Task 9–10 через запуск приложения.

- [ ] **Step 1: Реализовать `Sources/Api/YandexMusicClient.swift`**

```swift
import Foundation

/// Тонкий клиент неофициального API Яндекс Музыки.
actor YandexMusicClient {
    static let clientId = "23cabbbdc6cd418abb4b39c32c41195d"
    static let station = "user:onyourwave"

    private let base = URL(string: "https://api.music.yandex.net")!
    private let token: String
    private let session = URLSession(configuration: .default)

    init(token: String) { self.token = token }

    enum APIError: Error { case http(Int), badURL }

    private func makeRequest(path: String, method: String = "GET", query: [URLQueryItem] = []) throws -> URLRequest {
        guard var comps = URLComponents(url: base.appending(path: path), resolvingAgainstBaseURL: false) else {
            throw APIError.badURL
        }
        if !query.isEmpty { comps.queryItems = query }
        guard let url = comps.url else { throw APIError.badURL }
        var req = URLRequest(url: url)
        req.httpMethod = method
        req.setValue("OAuth \(token)", forHTTPHeaderField: "Authorization")
        req.setValue("YandexMusicAndroid/24023621", forHTTPHeaderField: "X-Yandex-Music-Client")
        req.setValue("Yandex-Music-API", forHTTPHeaderField: "User-Agent")
        return req
    }

    private func send<T: Decodable>(_ req: URLRequest, as type: T.Type) async throws -> T {
        let (data, resp) = try await session.data(for: req)
        if let http = resp as? HTTPURLResponse, !(200..<300).contains(http.statusCode) {
            throw APIError.http(http.statusCode)
        }
        return try JSONDecoder().decode(T.self, from: data)
    }

    func accountStatus() async throws -> AccountStatusResponse {
        try await send(makeRequest(path: "/account/status"), as: AccountStatusResponse.self)
    }

    func waveTracks() async throws -> StationTracksResponse {
        try await send(
            makeRequest(path: "/rotor/station/\(Self.station)/tracks",
                        query: [URLQueryItem(name: "settings2", value: "true")]),
            as: StationTracksResponse.self
        )
    }

    func downloadInfo(trackId: String) async throws -> [DownloadInfo] {
        try await send(makeRequest(path: "/tracks/\(trackId)/download-info"),
                       as: DownloadInfoResponse.self).result
    }

    /// Сырой GET (для XML download-info URL).
    func rawGet(_ urlString: String) async throws -> String {
        guard let url = URL(string: urlString) else { throw APIError.badURL }
        var req = URLRequest(url: url)
        req.setValue("Yandex-Music-API", forHTTPHeaderField: "User-Agent")
        let (data, resp) = try await session.data(for: req)
        if let http = resp as? HTTPURLResponse, !(200..<300).contains(http.statusCode) {
            throw APIError.http(http.statusCode)
        }
        return String(decoding: data, as: UTF8.self)
    }

    /// Минимальный rotor-feedback (старт радио / старт трека).
    func sendFeedback(type: String, trackId: String? = nil) async {
        var body: [String: Any] = ["type": type, "timestamp": ISO8601DateFormatter().string(from: .now)]
        if let trackId { body["trackId"] = trackId }
        guard var req = try? makeRequest(path: "/rotor/station/\(Self.station)/feedback", method: "POST"),
              let data = try? JSONSerialization.data(withJSONObject: body) else { return }
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = data
        _ = try? await session.data(for: req)
    }
}
```

- [ ] **Step 2: Собрать — убедиться, что компилируется**

Run: `./test.sh`
Expected: `** TEST SUCCEEDED **` (новый файл компилируется, существующие тесты зелёные).

- [ ] **Step 3: Commit**

```bash
git add Sources/Api/YandexMusicClient.swift
git commit -m "feat: YandexMusicClient — account/wave/download-info/feedback"
```

---

## Task 8: AuthService + LoginWebView — вход через WebView

**Files:**
- Create: `Sources/Auth/AuthService.swift`
- Create: `Sources/Auth/LoginWebView.swift`

- [ ] **Step 1: Реализовать `Sources/Auth/AuthService.swift`**

```swift
import Foundation

/// Хранение OAuth-токена и признак авторизации.
@MainActor
@Observable
final class AuthService {
    private let store = KeychainStore(service: "ru.ifonin.yamusic")
    private let account = "oauth-token"

    private(set) var token: String?

    init() {
        token = store.get(account: account)
    }

    var isAuthorized: Bool { token != nil }

    var loginURL: URL {
        URL(string: "https://oauth.yandex.ru/authorize?response_type=token&client_id=\(YandexMusicClient.clientId)")!
    }

    func handleRedirect(_ url: String) -> Bool {
        guard let extracted = TokenExtractor.accessToken(from: url) else { return false }
        try? store.set(extracted, account: account)
        token = extracted
        return true
    }

    func signOut() {
        store.delete(account: account)
        token = nil
    }
}
```

- [ ] **Step 2: Реализовать `Sources/Auth/LoginWebView.swift`**

```swift
import SwiftUI
import WebKit

/// SwiftUI-обёртка над WKWebView для OAuth-входа.
/// Cookie хранятся в persistent default-хранилище → повторный вход без пароля.
struct LoginWebView: NSViewRepresentable {
    let url: URL
    let onToken: (String) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(onToken: onToken) }

    func makeNSView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()
        let webView = WKWebView(frame: .zero, configuration: config)
        webView.navigationDelegate = context.coordinator
        webView.load(URLRequest(url: url))
        return webView
    }

    func updateNSView(_ nsView: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKNavigationDelegate {
        let onToken: (String) -> Void
        init(onToken: @escaping (String) -> Void) { self.onToken = onToken }

        func webView(_ webView: WKWebView,
                     decidePolicyFor navigationAction: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            if let urlString = navigationAction.request.url?.absoluteString,
               let token = TokenExtractor.accessToken(from: urlString) {
                onToken(token)
                decisionHandler(.cancel)
                return
            }
            decisionHandler(.allow)
        }
    }
}
```

- [ ] **Step 3: Собрать — убедиться, что компилируется**

Run: `./test.sh`
Expected: `** TEST SUCCEEDED **`.

- [ ] **Step 4: Commit**

```bash
git add Sources/Auth/AuthService.swift Sources/Auth/LoginWebView.swift
git commit -m "feat: AuthService + LoginWebView — вход через WebView и Keychain"
```

---

## Task 9: TrackResolver + AudioPlayer — resolve и воспроизведение

**Files:**
- Create: `Sources/Api/TrackResolver.swift`
- Create: `Sources/Player/AudioPlayer.swift`

- [ ] **Step 1: Реализовать `Sources/Api/TrackResolver.swift`**

```swift
import Foundation

/// Превращает trackId в играбельный URL.
/// ЕДИНСТВЕННАЯ точка, которую затронет смена схемы доставки аудио у Яндекса.
struct TrackResolver {
    let client: YandexMusicClient

    enum ResolveError: Error { case noMp3Variant, badDownloadInfoXML }

    func directURL(trackId: String) async throws -> URL {
        let variants = try await client.downloadInfo(trackId: trackId)
        guard let best = variants
            .filter({ $0.codec == "mp3" })
            .max(by: { $0.bitrateInKbps < $1.bitrateInKbps }) else {
            throw ResolveError.noMp3Variant
        }
        let xml = try await client.rawGet(best.downloadInfoUrl)
        guard let info = DownloadInfoXML.parse(xml) else {
            throw ResolveError.badDownloadInfoXML
        }
        let link = TrackSigner.directLink(host: info.host, path: info.path, ts: info.ts, s: info.s)
        guard let url = URL(string: link) else { throw ResolveError.badDownloadInfoXML }
        return url
    }
}
```

- [ ] **Step 2: Реализовать `Sources/Player/AudioPlayer.swift`**

```swift
import AVFoundation

/// Обёртка над AVPlayer для проигрывания одного URL (фаза 0).
@MainActor
final class AudioPlayer {
    private var player: AVPlayer?

    func play(url: URL) {
        let headers = ["User-Agent": "Yandex-Music-API"]
        let asset = AVURLAsset(url: url, options: ["AVURLAssetHTTPHeaderFieldsKey": headers])
        let item = AVPlayerItem(asset: asset)
        let player = AVPlayer(playerItem: item)
        self.player = player
        player.play()
    }

    func stop() {
        player?.pause()
        player = nil
    }
}
```

- [ ] **Step 3: Собрать — убедиться, что компилируется**

Run: `./test.sh`
Expected: `** TEST SUCCEEDED **`.

- [ ] **Step 4: Commit**

```bash
git add Sources/Api/TrackResolver.swift Sources/Player/AudioPlayer.swift
git commit -m "feat: TrackResolver + AudioPlayer — resolve ссылки и воспроизведение"
```

---

## Task 10: AppState + RootView — связать срез воедино

**Files:**
- Create: `Sources/App/AppState.swift`
- Modify: `Sources/App/RootView.swift` (полная замена заглушки из Task 1)
- Modify: `Sources/App/YaMusicApp.swift` (внедрить AppState)

- [ ] **Step 1: Реализовать `Sources/App/AppState.swift`**

```swift
import Foundation
import SwiftUI

@MainActor
@Observable
final class AppState {
    enum Phase: Equatable {
        case loggedOut
        case loadingAccount
        case ready(name: String, hasPlus: Bool)
        case playing(title: String, artist: String)
        case failed(String)
    }

    let auth = AuthService()
    private let player = AudioPlayer()

    var phase: Phase = .loggedOut
    var showingLogin = false

    func start() async {
        guard auth.isAuthorized else { phase = .loggedOut; return }
        await loadAccount()
    }

    func onLoggedIn() async {
        showingLogin = false
        await loadAccount()
    }

    private func client() -> YandexMusicClient? {
        guard let token = auth.token else { return nil }
        return YandexMusicClient(token: token)
    }

    func loadAccount() async {
        guard let client = client() else { phase = .loggedOut; return }
        phase = .loadingAccount
        do {
            let status = try await client.accountStatus()
            let name = status.result.account.displayName ?? status.result.account.login ?? "—"
            phase = .ready(name: name, hasPlus: status.result.plus?.hasPlus ?? false)
        } catch {
            phase = .failed("Не удалось получить аккаунт: \(error)")
        }
    }

    func playWave() async {
        guard let client = client() else { phase = .loggedOut; return }
        do {
            await client.sendFeedback(type: "radioStarted")
            let wave = try await client.waveTracks()
            guard let track = wave.result.sequence.first?.track else {
                phase = .failed("Волна вернула пустую очередь")
                return
            }
            await client.sendFeedback(type: "trackStarted", trackId: track.id)
            let url = try await TrackResolver(client: client).directURL(trackId: track.id)
            player.play(url: url)
            phase = .playing(title: track.title, artist: track.artistNames)
        } catch {
            phase = .failed("Не удалось включить волну: \(error)")
        }
    }

    func stop() {
        player.stop()
        Task { await loadAccount() }
    }

    func signOut() {
        player.stop()
        auth.signOut()
        phase = .loggedOut
    }
}
```

- [ ] **Step 2: Заменить `Sources/App/RootView.swift` целиком**

```swift
import SwiftUI

struct RootView: View {
    @Environment(AppState.self) private var app

    var body: some View {
        @Bindable var app = app
        VStack(spacing: 16) {
            switch app.phase {
            case .loggedOut:
                content(icon: "person.crop.circle.badge.plus", title: "Вход не выполнен") {
                    Button("Войти") { app.showingLogin = true }
                        .buttonStyle(.borderedProminent)
                }
            case .loadingAccount:
                ProgressView("Загружаю аккаунт…")
            case let .ready(name, hasPlus):
                content(icon: "person.crop.circle.fill", title: name) {
                    Text(hasPlus ? "Плюс активен" : "Плюс не активен")
                        .foregroundStyle(hasPlus ? .green : .red)
                    Button("Играть волну") { Task { await app.playWave() } }
                        .buttonStyle(.borderedProminent)
                        .disabled(!hasPlus)
                    Button("Выйти") { app.signOut() }
                }
            case let .playing(title, artist):
                content(icon: "waveform", title: title) {
                    Text(artist).foregroundStyle(.secondary)
                    Button("Стоп") { app.stop() }
                        .buttonStyle(.bordered)
                }
            case let .failed(message):
                content(icon: "exclamationmark.triangle", title: "Ошибка") {
                    Text(message).font(.callout).foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                    Button("Назад") { Task { await app.loadAccount() } }
                }
            }
        }
        .padding(40)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .sheet(isPresented: $app.showingLogin) {
            LoginWebView(url: app.auth.loginURL) { token in
                _ = app.auth.handleRedirect("#access_token=\(token)")
                Task { await app.onLoggedIn() }
            }
            .frame(width: 480, height: 640)
        }
        .task { await app.start() }
    }

    @ViewBuilder
    private func content<C: View>(icon: String, title: String, @ViewBuilder controls: () -> C) -> some View {
        Image(systemName: icon).font(.system(size: 44)).foregroundStyle(.tint)
        Text(title).font(.title2.weight(.semibold)).multilineTextAlignment(.center)
        controls()
    }
}
```

- [ ] **Step 3: Обновить `Sources/App/YaMusicApp.swift`**

```swift
import SwiftUI

@main
struct YaMusicApp: App {
    @State private var app = AppState()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(app)
                .frame(minWidth: 420, minHeight: 320)
        }
        .windowResizability(.contentMinSize)
    }
}
```

- [ ] **Step 4: Собрать и запустить — ручная проверка среза**

Run: `./run.sh`
Expected:
1. Окно открывается с кнопкой «Войти» (если токена в Keychain нет) — AC-0.2.
2. «Войти» → откроется страница входа Яндекса; после входа окно показывает имя аккаунта и «Плюс активен» — AC-0.3.
3. «Играть волну» → слышен звук, на экране название и исполнитель — AC-0.5, AC-0.6.

- [ ] **Step 5: Проверить персистентность авторизации**

Run: `./run.sh` (второй раз)
Expected: приложение открывается сразу в состоянии `ready` (имя аккаунта), без повторного входа — AC-0.4.

- [ ] **Step 6: Commit**

```bash
git add Sources/App/AppState.swift Sources/App/RootView.swift Sources/App/YaMusicApp.swift
git commit -m "feat: связать вертикальный срез — вход, аккаунт, волна, звук"
```

---

## Task 11: Обработка ошибок и финальная приёмка

**Files:**
- Modify: `Sources/App/AppState.swift` (если по итогам проверки нужны правки сообщений/ретраев)

- [ ] **Step 1: Проверить сценарий «нет сети»**

Отключить Wi-Fi, запустить `./run.sh`, нажать «Играть волну».
Expected: приложение не падает, показывает состояние `failed` с понятным текстом — AC-0.7. Включить Wi-Fi обратно, «Назад» возвращает к аккаунту.

- [ ] **Step 2: Проверить сценарий «истёкший/битый токен»**

Временно испортить токен: в коде `AuthService` ничего не меняем, а вручную через приложение нажать «Выйти» и снова «Войти» — убедиться, что повторный вход проходит без ввода пароля (cookie сохранены) — проверка REQ-003 из спеки.

- [ ] **Step 3: Прогнать весь чек-лист Acceptance Criteria спеки**

Пройти по пунктам AC-0.1 … AC-0.7 из `docs/spec-phase0-skeleton.md`, отметить каждый.

- [ ] **Step 4: Финальный прогон тестов**

Run: `./test.sh`
Expected: `** TEST SUCCEEDED **` — все unit-тесты (TokenExtractor, KeychainStore, TrackSigner, DownloadInfoXML, Models) зелёные.

- [ ] **Step 5: Commit (если были правки)**

```bash
git add -A
git commit -m "chore: финальная приёмка нулевой фазы — все AC выполнены"
```

---

## Self-Review (выполнено при написании плана)

**Spec coverage:**
- §4.1 Авторизация → Task 2 (TokenExtractor), Task 3 (Keychain), Task 8 (AuthService/LoginWebView), Task 10 (UI-поток). REQ-003 (cookie) → Task 8 (persistent dataStore) + Task 11 Step 2.
- §4.2 Сетевой клиент → Task 6 (модели), Task 7 (YandexMusicClient).
- §4.3 TrackResolver (подпись) → Task 4 (TrackSigner), Task 5 (XML), Task 9 (resolver-оркестрация).
- §4.4 Воспроизведение → Task 9 (AudioPlayer), Task 10 (запуск).
- §4.5 UI → Task 1 (заглушка), Task 10 (состояния).
- §4.6 Сборка/запуск → Task 1 (project.yml, run.sh, test.sh, .vscode).
- §5 Acceptance Criteria AC-0.1…0.7 → проверки в Task 1, 10, 11.

**Placeholder scan:** код приведён полностью в каждом шаге; golden-значение подписи вычислено заранее; плейсхолдеров нет.

**Type consistency:** `TokenExtractor.accessToken(from:)`, `KeychainStore.set/get/delete(account:)`, `TrackSigner.directLink(host:path:ts:s:)`, `DownloadInfoXML.parse(_:)` с полями `host/path/ts/s`, `YandexMusicClient.{accountStatus,waveTracks,downloadInfo,rawGet,sendFeedback}`, `TrackResolver.directURL(trackId:)`, `AudioPlayer.play(url:)/stop()`, `AppState.Phase` — имена согласованы между задачами.

**Известное ограничение:** сетевой слой и воспроизведение не покрыты автотестами (зависят от живого токена/сети) — это сознательный YAGNI для walking skeleton; проверяются вручную по Acceptance Criteria.
