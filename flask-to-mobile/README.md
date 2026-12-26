# Alexis → мобильное приложение (адаптация под WebPython)

Клиенты для вашего Flask-проекта **Alexis**: https://github.com/Elektron0110/WebPython

## Шаг 1. Добавить API в ваш проект

Скопируйте `api_blueprint.py` в папку `Site/` репозитория WebPython и добавьте
в `Site/App.py` (рядом с остальными `register_blueprint`):

```python
from api_blueprint import api_bp
app.register_blueprint(api_bp)
```

Готово — `/api/*` работает внутри вашего сайта и читает те же источники, что и
HTML-страницы:

| Эндпоинт | Данные проекта | Раздел сайта |
|---|---|---|
| `GET /api/info` | — | общая информация |
| `GET /api/news` | `news.json` | главная `/` |
| `GET /api/posts?page=N`, `GET /api/posts/<id>` | `blog.helpfile` | `/blog` |
| `GET /api/library`, `GET /api/library/<slug>` | `lets/`, `lets.json` | `/lets` |
| `GET /api/weather` | файл `data` (MQTT-срез) | метеонаблюдения |
| `GET /api/profile` | session + `UserInfo` (SQLite) | `/lk` |
| `GET /api/services` | — | список сервисов |
| `GET /api/stations?q=` | `static/stations` | `/train` |
| `POST /api/contact` | — | обратная связь |

Все эндпоинты устойчивы к отсутствию файлов (вернут пустой список, а не 500).

Проверка без всего проекта (автономный демо-сервер с тестовыми данными):

```bash
pip install flask
python app.py            # сам создаст демо news.json/blog.helpfile/lets/data
curl http://localhost:5000/api/posts
```

## Шаг 2. Мобильные клиенты

### Flutter (`mobile_app/`) — нативный UI поверх API
- `lib/api.dart` — Dio-клиент под контракт выше;
- `lib/main.dart` — вкладки Лента / Блог / Библиотека / Метео, обработка ошибок сети с кнопкой «Повторить».

```bash
flutter create mobile_app --platforms=android   # если ещё нет каркаса
# pubspec.yaml -> dependencies: dio
flutter build apk --release --dart-define=API_BASE_URL=https://s762672.cloudpub.ru
```

### Android на Java (`../android-app/`) — без сторонних библиотек
Вкладки: Лента (`/api/news`), Блог (`/api/posts`), Метео (`/api/weather`).
Перед сборкой поменяйте `BASE_URL` в `ApiClient.java` на адрес сервера.

### WebView-обёртка (`webview_option.py`)
Самый быстрый путь: Alexis уже отдаёт мобильные шаблоны (`Mlogin.html`, `MLK.html`…),
поэтому достаточно открыть сайт во Flutter WebView — см. пример в docstring.

## Замечания по безопасности
- В проде обслуживайте сайт через gunicorn/cheroot за nginx с HTTPS; `debug=True` только для разработки.
- `POST /api/contact` стоит дополнить rate-limiting и переадресацией в вашу внутреннюю почту (`MMess`).
- Не публикуйте `secret.helpfile` и keystore в git; для релизной подписи используйте ключ вне репозитория.
