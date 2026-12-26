"""
Вариант WebView для сайта Alexis (github.com/Elektron0110/WebPython).

Сайт Alexis отдаёт ТОЛЬКО HTML (JSON API нет и не планируется), поэтому
единственный корректный путь мобильного клиента — показывать сами
HTML-страницы сайта в WebView. Это реализовано в обоих клиентах:

  * android-app/  — Android (WebView, панель разделов, история «Назад»)
  * flask-to-mobile/mobile_app/ — Flutter (webview_flutter)

Преимущества именно для Alexis:
  * проект уже содержит мобильные шаблоны (Mlogin.html, MLK.html,
    Mwriter.html, MailBase.html с <meta viewport>) — они отрисуруются как есть;
  * формы (/mail вход, /writer публикация) работают: POST уходит на сайт,
    куки Flask-сессии сохраняются WebView;
  * новый раздел сайта = одна строка в списке разделов клиента.

Разметка страниц (маршруты App.py/Site.py):
    /            главная (news)        /lets     библиотека
    /blog        блог                  /Ums/pressure    метео (new_broker)
    /lk          личный кабинет        /tests    тесты
    /mail        почта                 /login    вход
"""

# --- Пример кода Flutter (mobile_app/lib/main.dart) -------------------------
FLUTTER_SNIPPET = r"""
import 'package:webview_flutter/webview_flutter.dart';

const siteUrl = String.fromEnvironment(
    'SITE_URL', defaultValue: 'https://s762672.cloudpub.ru');

final controller = WebViewController()
  ..setJavaScriptMode(JavaScriptMode.unrestricted)
  ..setNavigationDelegate(NavigationDelegate(
      onPageStarted: (_) => setState(() => loading = true),
      onPageFinished: (_) => setState(() => loading = false)))
  ..loadRequest(Uri.parse('$siteUrl/blog'));

WebViewWidget(controller: controller);
"""

# --- Пример кода Android (android-app MainActivity.java) --------------------
ANDROID_SNIPPET = r"""
WebView web = findViewById(R.id.web);
web.getSettings().setJavaScriptEnabled(true);
web.getSettings().setDomStorageEnabled(true);
web.setWebViewClient(new WebViewClient() {
    @Override public boolean shouldOverrideUrlLoading(
            WebView v, WebResourceRequest r) {
        return !r.getUrl().toString().startsWith(BASE_URL); // внешние — в браузер
    }
});
web.loadUrl("https://s762672.cloudpub.ru");   // страницы Alexis (только HTML)
"""

# Альтернатива без написания приложения: сайт уже отдаёт manifest.json
# (name "Alexis", display standalone) -> добавить на страницы ссылку
#   <link rel="manifest" href="/static/manifest.json">
# и Alexis установится как PWA из браузера Chrome без APK вообще.
