# Android-приложение (.APK) для личного Flask-сайта

Нативное Android-приложение (Java, без Kotlin/Flutter — только стандартный Gradle + AndroidX),
которое повторяет разделы сайта и берёт данные из JSON API Flask (`/api/profile`, `/api/posts`, `/api/projects`).

## Готовые сборки

| Файл | Описание |
|---|---|
| `app/build/outputs/apk/debug/app-debug.apk` | debug-сборка (подписана отладочным ключом, ставится сразу) |
| `app/build/outputs/apk/release/app-release.apk` | release-сборка, подписана ключом `release.keystore` |

Копии лежат в `../flask-to-mobile/personalsite-debug.apk` и `personalsite-release.apk`.

## Установка на телефон

```bash
adb install app/build/outputs/apk/debug/app-debug.apk
# или скинуть .apk на телефон и открыть (разрешить установку из неизвестных источников)
```

## Структура

```
android-app/
├── settings.gradle / build.gradle / gradle.properties
├── release.keystore                  # ключ подписи release (пароль: changeit!)
└── app/
    ├── build.gradle                  # applicationId, minSdk 21, targetSdk 34, подпись
    └── src/main/
        ├── AndroidManifest.xml       # INTERNET, usesCleartextTraffic (для локального HTTP)
        ├── java/com/example/personalsite/
        │   ├── ApiClient.java        # HttpURLConnection → JSON; BASE_URL здесь
        │   └── MainActivity.java     # вкладки Профиль/Блог/Проекты, pull-to-refresh
        └── res/                      # layout, темы, иконка
```

## Сборка с нуля

Требуется JDK 17 и Android SDK (platforms;android-34, build-tools;34.0.0):

```bash
export ANDROID_HOME=/path/to/android-sdk
echo "sdk.dir=$ANDROID_HOME" > local.properties
gradle assembleDebug     # или assembleRelease
```

## Как поменять адрес сервера

В `ApiClient.java`:
```java
public static final String BASE_URL = "http://10.0.2.2:5000"; // эмулятор → localhost хоста
// для реального телефона: http://IP-компьютера:5000 (одна Wi-Fi сеть)
// для продакшена: https://ваш-сайт.ru  (тогда useCleartextTraffic можно убрать)
```

## Замечания
- Совместимость с эндпоинтами Flask: `/api/posts` отдаёт `{"items": [...]}`, `/api/projects` — массив напрямую (клиент это учитывает).
- Для Google Play нужен App Bundle (`bundleRelease`) и собственный ключ подписи; прямой `.apk` ставится вручную или раздаётся с сайта.
- Смените пароли в `app/build.gradle` и перегенерируйте `release.keystore` перед публикацией.
