#!/usr/bin/env python3
"""PoC: проверка выполнимости лёгкого клиента Яндекс Музыки.

Цепочка проверок:
  1. авторизация по OAuth-токену
  2. наличие подписки Плюс
  3. получение треков из «Моей волны» (rotor / onyourwave)
  4. получение играбельной ссылки на первый трек
  5. (опц.) проигрывание 10 секунд через afplay

Токен берётся из переменной окружения YM_TOKEN или из файла .token рядом со скриптом.
"""
import os
import pathlib
import subprocess
import sys
import tempfile

from yandex_music import Client


def get_token() -> str:
    tok = os.environ.get("YM_TOKEN", "").strip()
    if tok:
        return tok
    f = pathlib.Path(__file__).with_name(".token")
    if f.exists():
        return f.read_text(encoding="utf-8").strip()
    sys.exit("Нет токена. Положи его в файл .token или экспортируй YM_TOKEN=...")


def main() -> None:
    play = "--play" in sys.argv
    token = get_token()

    print("1. Авторизация…")
    client = Client(token).init()
    acc = client.account_status()
    print(f"   ✓ вход как: {acc.account.display_name or acc.account.login}")

    print("2. Подписка…")
    has_plus = bool(acc.plus and acc.plus.has_plus)
    sub = acc.subscription
    print(f"   {'✓' if has_plus else '✗'} Плюс: {has_plus}; "
          f"подписка: {bool(sub and (sub.auto_renewable or sub.non_auto_renewable_remainder))}")

    print("3. «Моя волна» (rotor onyourwave)…")
    station_id = "user:onyourwave"
    tracks_result = client.rotor_station_tracks(station_id)
    seq = tracks_result.sequence or []
    print(f"   ✓ пришло треков в очереди: {len(seq)}")
    if not seq:
        sys.exit("   ✗ Очередь пуста — волна ничего не вернула.")

    first = seq[0].track
    artists = ", ".join(a.name for a in (first.artists or [])) or "—"
    print(f"   ▶ первый трек: {artists} — {first.title} (id={first.id})")

    print("4. Играбельная ссылка…")
    info = first.get_download_info()
    if not info:
        sys.exit("   ✗ download_info пуст — ссылки недоступны (защищённая доставка).")
    best = max(info, key=lambda di: di.bitrate_in_kbps or 0)
    print(f"   формат: {best.codec} @ {best.bitrate_in_kbps} kbps")
    try:
        link = best.get_direct_link()
    except Exception as e:  # noqa: BLE001
        sys.exit(f"   ✗ не удалось получить прямую ссылку: {e!r}")
    print(f"   ✓ прямая ссылка получена: {link[:70]}…")

    if play:
        print("5. Проигрываю 10 секунд…")
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            path = tmp.name
        first.download(path, codec=best.codec, bitrate_in_kbps=best.bitrate_in_kbps)
        size = os.path.getsize(path)
        print(f"   ✓ скачано {size/1024:.0f} КБ во временный файл")
        subprocess.run(["afplay", "-t", "10", path], check=False)
        os.unlink(path)

    print("\n✅ ВСЯ ЦЕПОЧКА РАБОТАЕТ. Лёгкий клиент технически реализуем.")


if __name__ == "__main__":
    main()
