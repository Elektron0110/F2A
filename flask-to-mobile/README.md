# Flask-сайт → мобильное приложение

Каркас проекта: личный сайт на Flask с JSON API + клиент для Flutter.

```
flask-to-mobile/
├── app.py                  # Flask: HTML-страницы + /api/* эндпоинты (JSON)
├── webview_option.py       # Вариант A: WebView-обёртка (быстро, но с минусами)
└── mobile_app/lib/
    ├── api.dart            # Dio-клиент для Flask API
    └── main.dart           # Экраны приложения (вкладки = разделы сайта)
```

## Быстрый старт

1. Бэкенд:
   ```bash
   pip install flask
   python app.py                 # http://localhost:5000
   curl http://localhost:5000/api/posts   # проверка API
   ```
2. Приложение (на машине с установленным Flutter SDK):
   ```bash
   flutter create --project-name my_site mobile_app_full
   cp mobile_app/lib/*.dart mobile_app_full/lib/
   cd mobile_app_full && flutter pub add dio
   flutter run                   # на эмуляторе Android baseUrl=10.0.2.2 уже настроен
   ```

## Архитектура в двух словах

Мобильное приложение не «кодирует» Flask заново — оно общается с ним по HTTP:

    [Flutter / React Native UI]  ⇄ JSON по HTTPS ⇄  [Flask /api/*]  ⇄  [SQLite/Postgres]

Поэтому объём работы на стороне сайта минимален: обернуть данные в `jsonify`
и вынести вBlueprint'ы (`/api/profile`, `/api/posts`, ...). Вся «копия
функционала» живёт в UI-слое приложения.

## Что ещё понадобится для реального проекта

- **Деплой API**: сайт должен быть доступен из интернета (Render, Railway, VPS + gunicorn + nginx + Let's Encrypt). В продакшене — только HTTPS.
- **CORS**, если API и веб-версия живут на разных доменах: `pip install flask-cors`.
- **Авторизация**, если на сайте есть личный кабинет: токены (JWT / flask-login + itsdangerous), а не сессии в куках.
- **Push-уведомления**: Firebase Cloud Messaging; Flask отправляет уведомления через FCM API при новых постах.
- **Кэш и офлайн-режим** в приложении (sqflift/hive), чтобы список постов открывался без сети.
- **PWA как альтернатива**: если нативные фичи не нужны, сайт достаточно превратить в PWA (манифест + service worker) — установится на телефон без магазинов приложений.
