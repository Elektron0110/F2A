import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';

/// Мобильное приложение сайта Alexis (github.com/Elektron0110/WebPython).
///
/// Сайт отдаёт только HTML, поэтому приложение — WebView-обёртка:
/// показывает страницы сайта (включая мобильные шаблоны Mlogin/MLK/Mwriter),
/// нижняя навигация соответствует маршрутам App.py/Site.py.
/// Вход по кукам Flask-сессии работает внутри WebView.

// Боевой адрес: https://s762672.cloudpub.ru
// Локально: flutter run --dart-define=SITE_URL=http://192.168.0.10:5000
const String siteUrl = String.fromEnvironment('SITE_URL',
    defaultValue: 'https://s762672.cloudpub.ru');

const List<(String, String)> sections = [
  ('Главная', '/'),
  ('Блог', '/blog'),
  ('Библиотека', '/lets'),
  ('Метео', '/Ums/pressure'),
  ('LK', '/lk'),
  ('Тесты', '/tests'),
  ('Почта', '/mail'),
  ('Вход', '/login'),
];

void main() => runApp(const AlexisApp());

class AlexisApp extends StatelessWidget {
  const AlexisApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Alexis',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(colorSchemeSeed: Colors.indigo, useMaterial3: true),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  late final WebViewController _controller;
  bool _loading = true;
  int _tab = 0;

  @override
  void initState() {
    super.initState();
    _controller = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted) // формы/JS сайта
      ..setBackgroundColor(Colors.white)
      ..setNavigationDelegate(NavigationDelegate(
        onPageStarted: (_) => setState(() => _loading = true),
        onPageFinished: (_) => setState(() => _loading = false),
        // Внешние ссылки — системным браузером не открываем: на Alexis они
        // ведут на те же разделы; при необходимости раскомментируйте:
        // onNavigationRequest: (req) => req.url.startsWith(siteUrl)
        //     ? NavigationDecision.navigate
        //     : NavigationDecision.prevent,
      ))
      ..loadRequest(Uri.parse(siteUrl + sections.first.$2));
  }

  void _open(int index) {
    setState(() => _tab = index);
    _controller.loadRequest(Uri.parse(siteUrl + sections[index].$2));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Alexis'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: 'Обновить',
            onPressed: () => _controller.reload(),
          ),
        ],
      ),
      body: Column(
        children: [
          if (_loading) const LinearProgressIndicator(minHeight: 2),
          Expanded(child: WebViewWidget(controller: _controller)),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: _open,
        // Показываем до 5 разделов, остальные — через меню на сайте
        destinations: [
          for (final s in sections.take(5))
            NavigationDestination(icon: const Icon(Icons.article), label: s.$1),
        ],
      ),
    );
  }
}
