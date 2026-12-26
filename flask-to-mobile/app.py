"""
Точка входа мобильного API для проекта Alexis (github.com/Elektron0110/WebPython).

ВАРИАНТ 1 (рекомендуемый — интеграция в ваш проект):
Скопируйте api_blueprint.py в папку Site/ вашего репозитория WebPython и
добавьте в Site/App.py две строки:

    from api_blueprint import api_bp
    app.register_blueprint(api_bp)

После этого весь /api/* работает внутри вашего сайта, с вашими session,
БД (UserInfo) и файлами данных (news.json, blog.helpfile, lets/, data).

ВАРИАНТ 2 (этот файл) — автономный запуск без клонирования всего проекта:
нужен только Flask. Данные читаются из DATA_DIR (по умолчанию — текущая
папка). Положите сюда копии news.json, blog.helpfile, lets/, data,
static/stations из сервера — или оставьте как есть: эндпоинты вернут
пустые, но валидные ответы (демо-контент добавлен ниже, если файлов нет).

Запуск:   pip install flask && python app.py
Проверка: curl http://localhost:5000/api/posts
"""
import os

from api_blueprint import api_bp, parse_blog  # noqa: F401  (контракт API)
from flask import Flask


def _seed_demo_files():
    """Если файлов данных WebPython рядом нет — создаём мини-демо, чтобы
    мобильное приложение можно было запустить сразу после clone."""
    if not os.path.exists("blog.helpfile"):
        with open("blog.helpfile", "w", encoding="utf-8") as f:
            f.write("Первый пост из Alexis\n"
                    "01.12.2026 12:00\n"
                    "Это демо-запись формата blog.helpfile: заголовок, дата, текст.\n\n"
                    "Мобильное приложение подключено к API\n"
                    "03.12.2026 09:30\n"
                    "Android и Flutter клиенты читают эти же данные через /api/*.")
    if not os.path.exists("news.json"):
        with open("news.json", "w", encoding="utf-8") as f:
            f.write('[{"text": "Обновлён сервис авиарейсов"}, {"text": "Добавлена метеостанция"}]')
    if not os.path.isdir("lets"):
        os.mkdir("lets")
        with open("lets/demo.txt", "w", encoding="utf-8") as f:
            f.write("?Демо?&Автор&Первая часть текста%Вторая часть")
        with open("lets.json", "w", encoding="utf-8") as f:
            f.write('{"demo.txt": "Демонстрационное произведение"}')
    if not os.path.exists("data"):
        with open("data", "w", encoding="utf-8") as f:
            f.write('{"Um1": {"Temperature": "21.35", "Humidity": "45.00", "Pressure": "101053.12"}}')


app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only")  # для тестов session;
# в проекте App.py уже читает secret.helpfile — там менять ничего не нужно.


@app.route("/")
def index():
    return ("<h1>Alexis — Mobile API</h1>"
            "<p>HTML-сайт живёт в WebPython/Site.py. Приложение использует /api/*</p>"
            "<ul><li><a href='/api/info'>/api/info</a></li>"
            "<li><a href='/api/posts'>/api/posts</a></li>"
            "<li><a href='/api/library'>/api/library</a></li>"
            "<li><a href='/api/weather'>/api/weather</a></li></ul>")


_seed_demo_files()
app.register_blueprint(api_bp)

if __name__ == "__main__":
    # host="0.0.0.0" — чтобы тестировать с телефона в локальной сети
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
