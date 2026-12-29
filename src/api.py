import json
from urllib.parse import urlsplit

import pysaju

from basis import InputError
from reading import read

HEADERS = {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "no-store",
}
VERSION = "1.2.0"


def handle(method, url, body=""):
    path = urlsplit(url).path.rstrip("/") or "/"
    status = 200
    if method == "OPTIONS":
        return 204, HEADERS, None
    if path in ("/", "/health") and method == "GET":
        payload = {
            "service": "st-future-api",
            "version": VERSION,
            "pysaju": pysaju.__version__,
            "endpoint": "POST /v1/reading",
            "status": "ok",
        }
    elif path == "/v1/reading" and method == "POST":
        try:
            payload = {"version": VERSION, **read(json.loads(body))}
        except (json.JSONDecodeError, RecursionError):
            status, payload = 400, {"error": "JSON 형식을 확인해 주세요."}
        except InputError as exc:
            status, payload = 422, {"error": str(exc)}
    elif path in ("/", "/health", "/v1/reading"):
        status, payload = 405, {"error": "요청 방식을 확인해 주세요."}
    else:
        status, payload = 404, {"error": "경로를 확인해 주세요."}
    return status, HEADERS, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
