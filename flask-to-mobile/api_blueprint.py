"""
JSON API поверх вашего Flask-проекта Alexis (github.com/Elektron0110/WebPython).

Ключевая идея: мобильное приложение НЕ переписывает логику сайта — оно читает
те же источники данных, что и шаблоны Site.py:
  - news.json            -> лента главной страницы ("/")
  - blog.helpfile        -> блог (/blog), тот же парсинг, что в Site.blog()
  - lets/ + lets.json    -> библиотека произведений (/lets)
  - data                 -> метеостанция (MQTT-срез из new_broker.fetch_current)
  - static/stations      -> справочник станций для /train
  -UserInfo/AuthUser     -> профиль авторизованного пользователя (SQLite)

Подключение к вашему проекту (файл лежит рядом с Site/App.py):

    # в App.py, после создания app (до register_blueprint(new_broker.app) — не важно где):
    from api_blueprint import api_bp
    app.register_blueprint(api_bp)

Все эндпоинты смонтированы под префиксом /api, поэтому существующие маршруты
сайта не затрагиваются. Десктопная версия сайта продолжает работать как работала.

Тест после запуска сайта:
    curl http://localhost:5000/api/info
    curl http://localhost:5000/api/posts
    curl http://localhost:5000/api/weather
"""
import json
import os
from datetime import datetime

from flask import Blueprint, jsonify, request, session

api_bp = Blueprint("api", __name__, url_prefix="/api")


# ---------------------------------------------------------------- helpers ---
def _read_json(name, default):
    """Читает JSON-файл из рабочей директории сайта; при отсутствии — default.

    В App.py Site.py аналогичные файлы (news.json, lets.json) открываются
    напрямую, но мобильный API не должен падать, если файла ещё нет.
    """
    try:
        with open(name, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _user_info(email):
    """Информация о профиле из БД проекта (модели UserInfo/AuthUser из App.py).

    Импортируем модели лениво: api_blueprint можно тестировать и без App.py.
    """
    try:
        from App import UserInfo
    except ImportError:
        return None
    ui = UserInfo.query.filter_by(email=email).first()
    if ui is None:
        return None
    return {
        "first_name": ui.f or "",
        "last_name": ui.s or "",
        "middle_name": ui.t or "",
        "phone": ui.tel or "",
        "birthday": ui.b_day or "",
        "mbti": ui.MBTI or "",
    }


def parse_blog(path="blog.helpfile"):
    """Тот же формат, что разбирает Site.py в /blog: записи разделены '\\n\\n',
    внутри записи: строка 1 — заголовок, строка 2 — дата '%d.%m.%Y %H:%M',
    остальные строки — текст."""
    try:
        raw = open(path, "r", encoding="utf-8").read()
    except OSError:
        return []
    posts = []
    for m in raw.split("\n\n"):
        lines = m.split("\n")
        if not lines or not lines[0].strip():
            continue
        date = ""
        if len(lines) > 1:
            try:
                date = datetime.strptime(lines[1], "%d.%m.%Y %H:%M").strftime("%d.%m.%Y %H:%M")
            except ValueError:
                date = lines[1]
        body = " ".join(lines[2:]) if len(lines) > 2 else ""
        posts.append({
            "id": len(posts) + 1,
            "title": lines[0],
            "date": date,
            "excerpt": body[:120] + ("…" if len(body) > 120 else ""),
            "body": body,
        })
    posts.reverse()  # свежие сверху — как в Site.blog()
    return posts


# ------------------------------------------------------------------- info ---
@api_bp.route("/info")
def api_info():
    """Общая информация о платформе (для шапки/экрана 'О сайте')."""
    return jsonify({
        "name": "Alexis",
        "tagline": "Веб-платформа на Python/Flask",
        "repo": "https://github.com/Elektron0110/WebPython",
        "sections": ["news", "blog", "library", "weather", "profile"],
    })


# ------------------------------------------------------------- main page ----
@api_bp.route("/news")
def api_news():
    """Лента новостей — источник тот же, что у '/' (news.json)."""
    news = _read_json("news.json", [])
    # news.json может быть списком строк или списком объектов — нормализуем
    items = []
    for i, n in enumerate(news):
        if isinstance(n, dict):
            items.append({"id": i + 1, **n})
        else:
            items.append({"id": i + 1, "text": str(n)})
    return jsonify({"items": items, "total": len(items)})


# ------------------------------------------------------------------ blog ----
@api_bp.route("/posts")
def api_posts():
    """Блог (/blog) с пагинацией: /api/posts?page=1&per_page=10."""
    posts = parse_blog()
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    start = (page - 1) * per_page
    return jsonify({"items": posts[start:start + per_page], "total": len(posts)})


@api_bp.route("/posts/<int:post_id>")
def api_post(post_id):
    posts = parse_blog()
    post = next((p for p in posts if p["id"] == post_id), None)
    if post is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(post)


# ---------------------------------------------------------------- library ---
@api_bp.route("/library")
def api_library():
    """Библиотека произведений (/lets): имена файлов lets/ + людские названия."""
    names = _read_json("lets.json", {})
    try:
        files = sorted(os.listdir("lets"))
    except OSError:
        files = []
    items = [
        {"slug": f, "title": names.get(f, f)}
        for f in files if not f.startswith(".")
    ]
    return jsonify({"items": items, "total": len(items)})


@api_bp.route("/library/<slug>")
def api_library_item(slug):
    """Текст произведения из lets/<slug> в том же формате ('%' — части,
    '&' — поля), что разбирает Site.let(). Возвращаем уже разобранно."""
    path = os.path.join("lets", slug)
    if "/" in slug or "\\" in slug or not os.path.isfile(path):
        return jsonify({"error": "not found"}), 404
    try:
        parts = [p.split("&") for p in
                 open(path, "r", encoding="utf-8").read().replace("\n", "").split("%")]
    except OSError:
        return jsonify({"error": "unreadable"}), 500
    title = slug
    body = parts
    # Заголовок вида ?<имя>? — как в Site.let()
    if parts and parts[0] and parts[0][0].startswith("?"):
        h = parts[0][0]
        end = h.find("?", 1)
        if end > 0:
            title = h[1:end]
            parts[0] = parts[0][1:]
        names = _read_json("lets.json", {})
        title = names.get(title, title)
    return jsonify({"slug": slug, "title": title, "parts": parts})


# ---------------------------------------------------------------- weather ---
@api_bp.route("/weather")
def api_weather():
    """Метеонаблюдения: читает файл-срез 'data' так же, как new_broker.fetch_current()."""
    try:
        raw = json.loads(open("data", "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return jsonify({"devices": [], "note": "нет данных метеостанции (файл 'data')"})
    devices = []
    for dev, metrics in raw.items():
        props = {}
        for key in ("Temperature", "Humidity", "Pressure"):
            try:
                v = float(metrics.get(key, "nan"))
            except (TypeError, ValueError):
                continue
            if v == v:  # not NaN
                props[key.lower()] = round(v, 2)
        if props:
            devices.append({"id": dev.lower(), "name": f"Метеостанция {dev}", **props})
    return jsonify({"devices": devices,
                    "updated": datetime.now().strftime("%d.%m.%Y %H:%M")})


# ---------------------------------------------------------------- profile ---
@api_bp.route("/profile")
def api_profile():
    """Профиль: гость видит 'Вход/Регистрацию', авторизованный — данные UserInfo."""
    if "email" in session:
        info = _user_info(session["email"]) or {}
        return jsonify({
            "logged_in": True,
            "name": info.get("first_name") or session.get("user", ""),
            "email": session["email"],
            "bio": " ".join(filter(None, [info.get("last_name"), info.get("middle_name")])),
            "contacts": {k: v for k, v in
                         {"phone": info.get("phone"), "mbti": info.get("mbti")}.items() if v},
        })
    return jsonify({
        "logged_in": False,
        "name": "Alexis",
        "bio": "Веб-платформа: авиарейсы, поезда, метеонаблюдения, библиотека, почта",
        "prompt": "Вход/Регистрация",
    })


# ---------------------------------------------------------------- services --
@api_bp.route("/services")
def api_services():
    """Список сервисов платформы — удобно для стартового экрана приложения."""
    return jsonify([
        {"id": "flight", "title": "Авиарейсы", "description": "Отслеживание полётов (FlightRadar24)"},
        {"id": "train", "title": "Поезда", "description": "Расписание РЖД"},
        {"id": "weather", "title": "Метеонаблюдения", "description": "Данные домашней метеостанции"},
        {"id": "sun", "title": "Солнечная активность", "description": "Мониторинг солнца"},
        {"id": "library", "title": "Библиотека", "description": "Каталог литературных произведений"},
        {"id": "tests", "title": "Тесты", "description": "MBTI и смысловые тесты"},
        {"id": "mail", "title": "Почта", "description": "Внутренняя почтовая система"},
    ])


@api_bp.route("/stations")
def api_stations():
    """Справочник ж/д станций (static/stations) для экрана /train."""
    try:
        lines = open("static/stations", "r", encoding="utf-8").read().splitlines()
    except OSError:
        return jsonify({"items": []})
    items = []
    for line in lines:
        if line.strip():
            c = line.split("\t")
            items.append({"code": c[0], "name": c[-1]})
    q = request.args.get("q", "").lower()
    if q:
        items = [i for i in items if q in i["name"].lower() or q in i["code"].lower()]
    return jsonify({"items": items[:200], "total": len(items)})


# ---------------------------------------------------------------- contact ---
@api_bp.route("/contact", methods=["POST"])
def api_contact():
    """Приём сообщений из приложения. В проекте перенаправьте на вашу почту
    (в App.py уже есть почтовая система MMess) или в Telegram-уведомление."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    message = (data.get("message") or "").strip()
    if not name or not message:
        return jsonify({"ok": False, "error": "name и message обязательны"}), 400
    # TODO: сохранение/отправка (например, создать MMess от имени сервиса поддержки)
    return jsonify({"ok": True, "received": {"name": name, "message": message}}), 201


if __name__ == "__main__":
    # Автономный запуск для проверки контракта API без всего проекта WebPython:
    #   python api_blueprint.py  ->  curl http://localhost:5000/api/posts
    from flask import Flask
    demo = Flask(__name__)
    demo.secret_key = "demo"
    demo.register_blueprint(api_bp)
    demo.run(host="0.0.0.0", port=5000, debug=True)
