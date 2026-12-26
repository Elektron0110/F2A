"""
Пример личного сайта на Flask с API для мобильного приложения.

Ключевая идея: мобильное приложение НЕ переписывает логику Flask —
оно общается с ним по HTTP (JSON). Поэтому сайт достаточно дополнить
API-слоем (/api/...), а интерфейс приложения строится поверх этих эндпоинтов.

Запуск:  pip install flask && python app.py
Тест:    curl http://localhost:5000/api/posts
"""
from flask import Flask, jsonify, request

app = Flask(__name__)

# "База данных" для примера
PROJECTS = [
    {"id": 1, "title": "Личный блог", "description": "Заметки о Python и вебе", "url": "https://example.com/blog"},
    {"id": 2, "title": "Pet-проект", "description": "Telegram-бот на aiohttp", "url": "https://github.com/example/bot"},
]

POSTS = [
    {"id": 1, "title": "Как я переехал на Flask", "date": "2026-10-01", "body": "Длинный текст поста..."},
    {"id": 2, "title": "Зачем нужен API", "date": "2026-11-02", "body": "Ещё один пост..."},
]


# ---------- HTML-версия (веб-сайт как был) ----------
@app.route("/")
def index():
    return "<h1>Мой личный сайт</h1><p>HTML-версия. Мобильное приложение использует /api/*</p>"


# ---------- JSON API для мобильного приложения ----------
@app.route("/api/profile")
def api_profile():
    return jsonify({
        "name": "Иван Петров",
        "bio": "Python-разработчик",
        "avatar_url": "https://example.com/avatar.png",
        "contacts": {"email": "me@example.com", "telegram": "@example"},
    })


@app.route("/api/projects")
def api_projects():
    return jsonify(PROJECTS)


@app.route("/api/posts")
def api_posts():
    # поддержка пагинации: /api/posts?page=1&per_page=10
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    start = (page - 1) * per_page
    return jsonify({"items": POSTS[start:start + per_page], "total": len(POSTS)})


@app.route("/api/posts/<int:post_id>")
def api_post(post_id):
    post = next((p for p in POSTS if p["id"] == post_id), None)
    if post is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(post)


@app.route("/api/contact", methods=["POST"])
def api_contact():
    data = request.get_json(silent=True) or {}
    # здесь — валидация и отправка письма / сохранение в БД
    return jsonify({"ok": True, "received": data}), 201


if __name__ == "__main__":
    # host="0.0.0.0" — чтобы тестировать с телефона в локальной сети
    app.run(host="0.0.0.0", port=5000, debug=True)
