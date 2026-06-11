#!/usr/bin/env python3
"""Одноразовое получение OAuth-токена Яндекс Музыки.

Использует client_id официального приложения Яндекс Музыки и implicit-flow:
после входа Яндекс редиректит на адрес с токеном в #access_token=...
Токен сохраняется в файл .token рядом со скриптом (через чат не передаётся).
"""
import pathlib
import re
import webbrowser

# client_id официального приложения Яндекс Музыки
CLIENT_ID = "23cabbbdc6cd418abb4b39c32c41195d"
AUTH_URL = (
    "https://oauth.yandex.ru/authorize"
    f"?response_type=token&client_id={CLIENT_ID}"
)


def main() -> None:
    print("Откроется браузер со страницей входа Яндекса.")
    print("После входа адресная строка станет вида:")
    print("  https://music.yandex.ru/#access_token=AQAA...&token_type=bearer&...\n")
    print(f"Если браузер не открылся сам — открой вручную:\n  {AUTH_URL}\n")
    webbrowser.open(AUTH_URL)

    raw = input("Вставь сюда ВЕСЬ адрес (или только токен) и нажми Enter:\n> ").strip()
    m = re.search(r"access_token=([\w.-]+)", raw)
    token = m.group(1) if m else raw
    if not token or len(token) < 20:
        raise SystemExit("Не похоже на токен. Попробуй ещё раз.")

    out = pathlib.Path(__file__).with_name(".token")
    out.write_text(token, encoding="utf-8")
    out.chmod(0o600)
    print(f"\n✓ Токен сохранён в {out} (права 600). Через чат он не проходил.")


if __name__ == "__main__":
    main()
