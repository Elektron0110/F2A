# Alexis → мобильное приложение (только HTML)

Сайт [Alexis](https://github.com/Elektron0110/WebPython) (`https://s762672.cloudpub.ru`)
отдаёт **только HTML** — JSON API не используется. Поэтому оба клиента здесь —
**WebView-обёртки**: показывают живые страницы сайта, включая его собственные
мобильные шаблоны (`Mlogin.html`, `MLK.html`, `Mwriter.html`).

Ничего менять в самом Flask-проекте **не нужно**.

## Варианты

| Путь | Что это |
|---|---|
| `../android-app/` | Android-приложение (Java, WebView): шапка, панель разделов, индикатор загрузки, кнопка «Назад» по истории сайта |
| `mobile_app/` | Flutter-клиент (`webview_flutter`): нижняя навигация по разделам, pull-обновление, адрес через `--dart-define=SITE_URL=...` |
| `webview_option.py` | Пояснения + короткие примеры; идея PWA через уже существующий `static/manifest.json` |

## Разделы (маршруты App.py / Site.py)

`/` главная · `/blog` блог · `/lets` библиотека · `/Ums/pressure` метео ·
`/lk` кабинет · `/tests` тесты · `/mail` почта · `/login` вход

Формы (вход, публикация заметок) работают внутри WebView: POST уходит на сайт,
куки Flask-сессии сохраняются автоматически.

## Сборка

Android:
```bash
cd ../android-app
# при необходимости поменяйте BASE_URL в MainActivity.java
./gradlew assembleRelease
```

Flutter:
```bash
cd mobile_app
flutter create . --platforms=android
flutter build apk --release --dart-define=SITE_URL=https://s762672.cloudpub.ru
```

## Замечания

* Для боевого HTTPS ничего дополнительно включать не нужно (`usesCleartextTraffic`
  остаётся только для локальной разработки через `http://10.0.2.2:5000`).
* Самый быстрый путь без APK: подключить `manifest.json` на страницах сайта —
  Alexis установится как PWA прямо из Chrome.
* Если позже захотите нативные экраны со списками — потребуется парсить HTML
  ответов (Jsoup / flutter_html) либо всё же добавить JSON-эндпоинты на сайте.
