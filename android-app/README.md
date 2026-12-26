# Alexis — Android-приложение F2A (WebView-обёртка над HTML-сайтом)

Нативное Android-приложение на Java (только Gradle + AndroidX AppCompat).
Проект **F2A** («Flask to Android»): сайт Alexis отдаёт **только HTML**,
поэтому приложение не обращается к JSON API, а показывает страницы сайта в WebView.

## Возможности

- Панель разделов по реальным маршрутам сайта Alexis (`Site.py` / `new_broker.py`):
  `/` · `/blog` · `/lets` · `/Ums/pressure` · `/sun` · `/tests` · `/mail` ·
  `/video` · `/films` · `/class` · `/lk`
- Вход и работа форм (почта, заметки) прямо в приложении: куки Flask-сессии
  сохраняет CookieManager WebView; мобильные шаблоны сайта
  (`Mlogin.html`, `MLK.html`, `Mwriter.html`) отрисуруются как есть.
- Внутренние ссылки открываются в приложении, внешние http(s)-ссылки —
  в браузере устройства, нестандартные схемы (`magnet:`, `mailto:` и т.п.) —
  системными обработчиками (на сайте есть раздача `.torrent`).
- Индикатор загрузки и плашка ошибки при недоступности сети/сервера.
- Аппаратная «Назад» листает историю сайта; кнопки громкости масштабируют страницу.

## Адрес сервера

`MainActivity.BASE_URL` — по умолчанию `https://s762672.cloudpub.ru`.
Для локальной разработки: `http://10.0.2.2:5000` (эмулятор Android) —
открытый HTTP разрешён политикой `res/xml/network_security_config.xml`
только для `10.0.2.2` и `localhost`; боевой сайт идёт по HTTPS.

## Сборка

```bash
cd android-app
gradle assembleDebug assembleRelease   # или ./gradlew, если добавлен wrapper
# APK: app/build/outputs/apk/debug/app-debug.apk
#      app/build/outputs/apk/release/app-release.apk (подписан release.keystore)
adb install app/build/outputs/apk/debug/app-debug.apk    # или скинуть APK на телефон
```

Требования: JDK 17, Android SDK Platform 34 (compileSdk/targetSdk 34, minSdk 21),
Gradle 8.x с плагином AGP 8.4.0 (берётся из google()/mavenCentral()).
Проект собран и проверен в этом репозитории: сборка проходит без ошибок,
release-APK подписан ключом `release.keystore` (alias `personalsite`).

⚠️ Пароль keystore (`changeit`) захардкожен в `app/build.gradle` — это приемлемо
для личного проекта, но перед публикацией в Google Play замените ключ и пароли
и вынесите их из репозитория (например, в `~/.gradle/gradle.properties`).

## Структура

```
android-app/
├── settings.gradle / build.gradle / gradle.properties
├── release.keystore                  # ключ подписи release
└── app/
    ├── build.gradle                  # minSdk 21, targetSdk 34, подпись release
    └── src/main/
        ├── AndroidManifest.xml       # разрешение INTERNET, label «Alexis»
        ├── java/com/example/personalsite/MainActivity.java  # WebView + разделы
        └── res/
            ├── layout/activity_main.xml      # шапка / tabbar / web / прогресс / ошибка
            ├── xml/network_security_config.xml
            ├── values/{colors,themes}.xml
            └── mipmap-anydpi-v26, drawable/  # адаптивная иконка
```

Артефакты сборки (`app/build/`, `.gradle/`, `local.properties`, `*.apk`)
в git не отслеживаются — см. `.gitignore`.

## Альтернатива: PWA

В репозитории Alexis уже есть `static/manifest.json` (name «Alexis»,
`display: standalone`), но он не подключён к шаблонам и содержит некорректные
поля (`start_URL` вместо `start_url`, `static` вместо `src` у иконок). Если
исправить манифест и добавить `<link rel="manifest">` в базовый шаблон сайта,
пользователи смогут ставить сайт «на домашний экран» без APK. WebView-обёртка
приложения при этом остаётся полностью автономной.
