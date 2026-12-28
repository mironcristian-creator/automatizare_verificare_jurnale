"""Server Django minimal (un singur fișier) pentru verificare-jurnale.html și proxy ANAF TVA v9.

Folosește Django deoarece Node.js nu este instalat pe acest sistem.
API-ul public ANAF (https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva) nu trimite
antete CORS și respinge cererile preflight OPTIONS, deci browserul nu îl poate apela direct.

Utilizare:
    python server.py          # pornește pe http://127.0.0.1:8765/
    python server.py --open   # pornește și deschide automat browserul
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import sys
import threading
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

import django
from django.conf import settings
from django.core.cache import cache
from django.core.management import execute_from_command_line
from django.core.wsgi import get_wsgi_application
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.urls import path
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

ANAF_URL = "https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva"
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY_BYTES = 8 * 1024
CACHE_TTL_SECONDS = 600  # 10 minute
APP_DIR = Path(__file__).resolve().parent
HTML_FILE = APP_DIR / "verificare-jurnale.html"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

if not settings.configured:
    settings.configure(
        DEBUG=False,
        SECRET_KEY=os.environ.get("DJANGO_SECRET_KEY") or secrets.token_urlsafe(32),
        ALLOWED_HOSTS=["127.0.0.1", "localhost"],
        ROOT_URLCONF=__name__,
        APPEND_SLASH=False,
        MIDDLEWARE=[
            "django.middleware.common.CommonMiddleware",
        ],
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": "anaf-proxy-cache",
            }
        },
        LOGGING={
            "version": 1,
            "disable_existing_loggers": False,
            "handlers": {"console": {"class": "logging.StreamHandler"}},
            "loggers": {"django": {"handlers": ["console"], "level": "INFO"}},
        },
    )
    django.setup()


def _validate_items(payload: object) -> list[dict]:
    items = [payload] if isinstance(payload, dict) else payload
    if not isinstance(items, list) or not (1 <= len(items) <= 10):
        raise ValueError("Cererea trebuie să conțină între 1 și 10 înregistrări {cui, data}.")
    clean: list[dict] = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Fiecare element trebuie să fie un obiect JSON.")
        raw_cui = re.sub(r"^RO\s*", "", str(item.get("cui", "")).strip(), flags=re.IGNORECASE)
        if not re.fullmatch(r"\d{2,10}", raw_cui):
            raise ValueError(f"CUI invalid: {item.get('cui')!r} (sunt acceptate 2-10 cifre).")
        data = str(item.get("data", "")).strip()
        if not DATE_RE.fullmatch(data):
            raise ValueError(f"Data invalidă: {data!r} (format așteptat YYYY-MM-DD).")
        clean.append({"cui": int(raw_cui), "data": data})
    return clean


def _is_same_origin(request: HttpRequest) -> bool:
    origin = request.headers.get("Origin")
    if not origin:
        return True
    host = request.get_host()
    port = f":{host.split(':', 1)[1]}" if ":" in host else ""
    return origin in {f"http://127.0.0.1{port}", f"http://localhost{port}"}


def _query_anaf(items: list[dict], bypass_cache: bool = False) -> tuple[int, dict, bool]:
    raw_key = json.dumps(items, sort_keys=True)
    cache_key = "anaf:" + hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
    if not bypass_cache:
        cached = cache.get(cache_key)
        if cached is not None:
            return 200, cached, True

    req = urllib.request.Request(
        ANAF_URL,
        data=raw_key.encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "VerificareJurnaleSAGA/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            status = resp.status
    except urllib.error.HTTPError as err:
        raw = err.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(raw)
        except json.JSONDecodeError:
            detail = {"message": raw[:500] or f"HTTP {err.code}"}
        return err.code, {"error": "ANAF a răspuns cu o eroare.", "status": err.code, "detail": detail}, False
    except urllib.error.URLError as err:
        return 502, {"error": f"Nu am putut contacta serverul ANAF: {err.reason}"}, False
    except TimeoutError:
        return 504, {"error": "Cererea către ANAF a expirat (timeout 15s)."}, False

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return 502, {"error": "Răspuns invalid (non-JSON) primit de la ANAF.", "detail": raw[:500]}, False

    if status == 200 and isinstance(data, dict):
        cache.set(cache_key, data, CACHE_TTL_SECONDS)
    return status, data, False


@require_GET
def index(request: HttpRequest) -> HttpResponse:
    if not HTML_FILE.is_file():
        return HttpResponse("verificare-jurnale.html lipsește.", status=404, content_type="text/plain; charset=utf-8")
    resp = HttpResponse(HTML_FILE.read_bytes(), content_type="text/html; charset=utf-8")
    resp["Cache-Control"] = "no-cache"
    return resp


@require_GET
def ping(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"ok": True, "service": "anaf-proxy", "framework": "django", "version": "v9"})


@csrf_exempt
@require_POST
def anaf_proxy(request: HttpRequest) -> JsonResponse:
    if not _is_same_origin(request):
        return JsonResponse({"error": "Origine nepermisă."}, status=403)
    if not request.body or len(request.body) > MAX_BODY_BYTES:
        return JsonResponse({"error": "Dimensiune cerere invalidă."}, status=400)
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse({"error": "JSON invalid."}, status=400)

    bypass_cache = request.headers.get("X-ANAF-Refresh") == "1"
    if isinstance(payload, dict) and payload.get("refresh") is True:
        bypass_cache = True
        payload = {"cui": payload.get("cui"), "data": payload.get("data")}

    try:
        items = _validate_items(payload)
    except ValueError as err:
        return JsonResponse({"error": str(err)}, status=400)

    status, result, from_cache = _query_anaf(items, bypass_cache=bypass_cache)
    resp = JsonResponse(result, status=status, json_dumps_params={"ensure_ascii": False})
    resp["Cache-Control"] = "no-store"
    resp["X-ANAF-Cache"] = "HIT" if from_cache else "MISS"
    return resp


@require_GET
def favicon(request: HttpRequest) -> HttpResponse:
    return HttpResponse(status=204)


urlpatterns = [
    path("", index),
    path("index.html", index),
    path("verificare-jurnale.html", index),
    path("api/anaf/ping", ping),
    path("api/anaf", anaf_proxy),
    path("favicon.ico", favicon),
]

application = get_wsgi_application()


def main() -> None:
    parser = argparse.ArgumentParser(description="Server Django local pentru verificare-jurnale.html (proxy ANAF TVA v9).")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Port local (implicit {DEFAULT_PORT}).")
    parser.add_argument("--open", action="store_true", help="Deschide automat pagina în browser.")
    args = parser.parse_args()

    url = f"http://{HOST}:{args.port}/"
    print(f"Verificare jurnale SAGA (Django) rulează la: {url}")
    print("Proxy ANAF activ la: /api/anaf -> " + ANAF_URL)
    print("Apasă Ctrl+C pentru a opri serverul.\n")

    if args.open:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    execute_from_command_line([sys.argv[0], "runserver", f"{HOST}:{args.port}", "--noreload"])


if __name__ == "__main__":
    main()
