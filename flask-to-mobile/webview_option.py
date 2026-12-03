"""
Вариант A (самый быстрый): мобильное приложение = WebView-обёртка Alexis.

Плюсы: ноль бэкенд-работы — сайт уже умеет мобильные шаблоны (Mlogin.html,
MLK.html, Mwriter.html, Mregister.html в WebPython/Site/templates).
Минусы: нет офлайн-кэша и нативных виджетов; для авторизации cookie должны
сохраняться WebView'ом (CookieManager.flush()).

Сборка: flutter pub add webview_flutter

Пример main.dart:

    import 'package:flutter/material.dart';
    import 'package:webview_flutter/webview_flutter.dart';

    void main() => runApp(AlexisApp());

    class AlexisApp extends StatelessWidget {
      // Адрес продакшена Alexis из README проекта:
      static const url = String.fromEnvironment(
          'SITE_URL', defaultValue: 'https://s762672.cloudpub.ru');

      @override
      Widget build(BuildContext context) {
        final controller = WebViewController()
          ..setJavaScriptMode(JavaScriptMode.unrestricted)
          ..setNavigationDelegate(NavigationDelegate(
              onProgress: (p) => debugPrint('load $p%')))
          ..loadRequest(Uri.parse(url));
        return MaterialApp(
          title: 'Alexis',
          home: Scaffold(body: WebViewWidget(controller: controller)),
        );
      }
    }

Запуск на реальном сервере:
    flutter run --dart-define=SITE_URL=https://s762672.cloudpub.ru

Для локальной разработки вместо https укажите http://10.0.2.2:5000 и
разрешите cleartext (см. android-app/app/src/main/AndroidManifest.xml).
"""
