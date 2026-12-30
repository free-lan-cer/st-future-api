import json
from urllib.parse import parse_qs, urlsplit

import pysaju

from basis import InputError
from reading import read
from personality import assess, questionnaire

HEADERS = {
    "Content-Type": "application/json; charset=utf-8",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Cache-Control": "no-store",
}
VERSION = "1.5.0"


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
            "personality": ["GET /v1/mbti/questions", "POST /v1/mbti/score"],
        }
    elif path == "/v1/mbti/questions" and method == "GET":
        query = parse_qs(urlsplit(url).query)
        try:
            questions = questionnaire(query["revision"][0]) if "revision" in query else questionnaire()
            payload = {"version": VERSION, **questions}
        except InputError as exc:
            status, payload = 422, {"error": str(exc)}
    elif path in ("/v1/reading", "/v1/mbti/score") and method == "POST":
        compute = read if path == "/v1/reading" else assess
        try:
            payload = {"version": VERSION, **compute(json.loads(body))}
        except (json.JSONDecodeError, RecursionError):
            status, payload = 400, {"error": "JSON 형식을 확인해 주세요."}
        except InputError as exc:
            status, payload = 422, {"error": str(exc)}
    elif path in ("/", "/health", "/v1/reading", "/v1/mbti/questions", "/v1/mbti/score"):
        status, payload = 405, {"error": "요청 방식을 확인해 주세요."}
    else:
        status, payload = 404, {"error": "경로를 확인해 주세요."}
    return status, HEADERS, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
