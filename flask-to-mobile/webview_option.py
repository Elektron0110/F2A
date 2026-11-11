# Вариант A: WebView-обёртка (самый быстрый способ «упаковать» сайт)
#
# Если редизайн под нативный UI не нужен, сайт можно просто открыть
# внутри мобильного приложения. Это делается за ~час через:
#   - Flutter + пакет webview_flutter
#   - React Native + react-native-webview
#   - Cordova Capacitor (capacitor add android/ios)
#   - Нативный Android: Activity с WebView-виджетом
#
# Пример для Flutter:

"""
import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';

void main() => runApp(MaterialApp(
  home: Scaffold(
    body: WebViewWidget(
      controller: WebViewController()..setJavaScriptMode(JavaScriptMode.unrestricted)
        ..loadRequest(Uri.parse('https://my-site.example.com')),
    ),
  ),
));
"""

# Минусы WebView-подхода: нет push-уведомлений «из коробки»,
# сайт должен быть адаптивным, приложение не примут в магазины,
# если оно — просто обёртка без добавленной ценности.
