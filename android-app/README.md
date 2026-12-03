# Android-приложение (.APK) — WebView-обёртка над сайтом Alexis

Нативное Android-приложение (Java, только стандартный Gradle + AndroidX).
Сайт [Alexis](https://github.com/Elektron0110/WebPython) отдаёт **только HTML**,
поэтому приложение не парсит JSON, а показывает страницы сайта в WebView:
верхняя панель разделов (`/`, `/blog`, `/lets`, `/Ums/pressure`, `/lk`, `/tests`,
`/mail`, `/login`) , индикатор загрузки, кнопка «Назад» по истории сайта.
Вход и публикация заметок работают через формы самого сайта (куки Flask-сессии
сохраняются WebView автоматически). Мобильные шаблоны Alexis
(`Mlogin.html`, `MLK.html`, `Mwriter.html`) отрисуруются как есть.

## Адрес сервера

`MainActivity.BASE_URL` — по умолчанию `https://s762672.cloudpub.ru`.
Для локальной разработки: `http://10.0.2.2:5000` (эмулятор).

## Сборка и установка

```bash
./gradlew assembleRelease        # APK: app/build/outputs/apk/release/app-release.apk
adb install app/build/outputs/apk/debug/app-debug.apk   # или скинуть APK на телефон
```

⚠️ лежавшие в репозитории старые APK собраны из прежней JSON-версии —
пересоберите их из текущих исходников.

## Структура

```
android-app/
├── settings.gradle / build.gradle / gradle.properties
├── release.keystore                  # ключ подписи release
└── app/
    ├── build.gradle                  # minSdk 21, targetSdk 34, подпись
    └── src/main/
        ├── AndroidManifest.xml       # INTERNET; cleartext — для dev-HTTP
        ├── java/com/example/personalsite/MainActivity.java   # WebView + разделы
        └── res/layout/activity_main.xml                      # шапка/tabbar/web
```
