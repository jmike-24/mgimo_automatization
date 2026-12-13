import os
import json
import base64
import re

from flask import Flask, request, jsonify
import gspread
from google.oauth2.service_account import Credentials

app = Flask(__name__)

# Путь к файлу ключа можно переопределить через переменную окружения.
CREDENTIALS_PATH = os.environ.get("CREDENTIALS_PATH", "credentials.json")

_sheet = None


def get_sheet():
    """Ленивая инициализация — подключаемся к таблице при первом запросе."""
    global _sheet
    if _sheet is None:
        spreadsheet_id = os.environ.get("SPREADSHEET_ID")
        if not spreadsheet_id:
            raise RuntimeError("Укажите SPREADSHEET_ID в переменных окружения")

        creds = Credentials.from_service_account_file(
            CREDENTIALS_PATH,
            scopes=["https://www.googleapis.com/auth/spreadsheets"],
        )
        gc = gspread.authorize(creds)
        _sheet = gc.open_by_key(spreadsheet_id).get_worksheet(0)
    return _sheet


@app.route("/", methods=["GET"])
def health():
    return "OK", 200


@app.route("/webhook", methods=["POST"])
def webhook():
    try:
        data = request.json
        print("Получены данные:", data)

        if not data:
            return jsonify({"error": "no data"}), 400

        row = parse_yandex_form(data)
        get_sheet().append_row(row)

        return jsonify({"status": "ok"}), 200

    except Exception as e:
        print("Ошибка:", e)
        return jsonify({"error": str(e)}), 500


def decode_value(value):
    if not isinstance(value, str):
        return value

    text = value

    # Шаг 1: если строка в Base64 — раскодируем (только если внутри есть escape-данные)
    try:
        candidate = base64.b64decode(value, validate=True).decode("utf-8")
        if "\\u" in candidate or re.search(r"(^|\s)u[0-9a-fA-F]{4}", candidate):
            text = candidate
    except Exception:
        pass

    # Шаг 2: литеральные \uXXXX (со слешами) → декодируем как JSON-строку
    if "\\u" in text:
        try:
            return json.loads('"' + text.replace('"', '\\"') + '"')
        except Exception:
            pass

    # Шаг 3: коды без слешей "u0421 u0438 ..." → символы
    tokens = text.strip().split(" ")
    if tokens and all(re.match(r"^u[0-9a-fA-F]{4}$", t) for t in tokens if t):
        return "".join(chr(int(t[1:], 16)) for t in tokens if t)

    return text


def parse_yandex_form(data):
    # Яндекс.Формы шлют JSON-RPC: данные лежат в params
    params = data.get("params", {})
    if not params:
        return []
    return [decode_value(v) for v in params.values()]


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 80))
    app.run(host="0.0.0.0", port=port)
