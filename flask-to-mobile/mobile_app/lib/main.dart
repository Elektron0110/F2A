// Главный экран приложения Alexis: вкладки соответствуют разделам сайта
// (Главная/news, Блог, Библиотека, Метео). Данные — только из /api/*.
import 'package:flutter/material.dart';
import 'api.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Alexis',
      theme: ThemeData(colorSchemeSeed: Colors.indigo, useMaterial3: true),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final _api = ApiClient();
  int _tab = 0;

  // Единый обработчик FutureBuilder: спиннер / ошибка с повтором / данные.
  Widget _state<T>(AsyncSnapshot<T> snap, Widget Function(T) builder,
      VoidCallback retry) {
    if (snap.connectionState == ConnectionState.waiting) {
      return const Center(child: CircularProgressIndicator());
    }
    if (snap.hasError) {
      return Center(
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          const Icon(Icons.cloud_off, size: 48),
          const SizedBox(height: 8),
          Text('Сервер недоступен:\n${snap.error!}', textAlign: TextAlign.center),
          const SizedBox(height: 8),
          FilledButton(onPressed: retry, child: const Text('Повторить')),
        ]),
      );
    }
    return builder(snap.data as T);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Alexis')),
      body: IndexedStack(
        index: _tab,
        children: [_buildNews(), _buildPosts(), _buildLibrary(), _buildWeather()],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home), label: 'Лента'),
          NavigationDestination(icon: Icon(Icons.article), label: 'Блог'),
          NavigationDestination(icon: Icon(Icons.menu_book), label: 'Библиотека'),
          NavigationDestination(icon: Icon(Icons.thermostat), label: 'Метео'),
        ],
      ),
    );
  }

  Widget _buildNews() {
    late final future = _api.getNews();
    return FutureBuilder(
      future: future,
      builder: (context, snap) => _state<List<dynamic>>(snap, (news) {
        if (news.isEmpty) return const Center(child: Text('Новостей пока нет'));
        return RefreshIndicator(
          onRefresh: () async => setState(() {}),
          child: ListView.separated(
            itemCount: news.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, i) => ListTile(
              leading: const Icon(Icons.campaign),
              title: Text('${news[i]['text']}'),
            ),
          ),
        );
      }, () => setState(() {})),
    );
  }

  Widget _buildPosts() {
    late final future = _api.getPosts();
    return FutureBuilder(
      future: future,
      builder: (context, snap) => _state<List<dynamic>>(snap, (posts) {
        if (posts.isEmpty) {
          return const Center(child: Text('Блог пуст (blog.helpfile)'));
        }
        return ListView.separated(
          itemCount: posts.length,
          separatorBuilder: (_, __) => const Divider(height: 1),
          itemBuilder: (context, i) => ListTile(
            title: Text(posts[i]['title']),
            subtitle: Text(posts[i]['date']),
            trailing: const Icon(Icons.chevron_right),
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(
                  builder: (_) =>
                      PostScreen(id: posts[i]['id'], api: _api)),
            ),
          ),
        );
      }, () => setState(() {})),
    );
  }

  Widget _buildLibrary() {
    late final future = _api.getLibrary();
    return FutureBuilder(
      future: future,
      builder: (context, snap) => _state<List<dynamic>>(snap, (items) {
        if (items.isEmpty) {
          return const Center(child: Text('Библиотека пуста (lets/)'));
        }
        return ListView.separated(
          itemCount: items.length,
          separatorBuilder: (_, __) => const Divider(height: 1),
          itemBuilder: (context, i) => ListTile(
            leading: const Icon(Icons.book),
            title: Text(items[i]['title']),
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(
                  builder: (_) => LibraryItemScreen(
                      slug: items[i]['slug'],
                      title: items[i]['title'],
                      api: _api)),
            ),
          ),
        );
      }, () => setState(() {})),
    );
  }

  Widget _buildWeather() {
    late final future = _api.getWeather();
    return FutureBuilder(
      future: future,
      builder: (context, snap) => _state<List<dynamic>>(snap, (devices) {
        if (devices.isEmpty) {
          return const Center(child: Text('Нет данных метеостанции'));
        }
        return ListView(
          children: [
            for (final d in devices)
              Card(
                margin: const EdgeInsets.all(8),
                child: ListTile(
                  title: Text(d['name']),
                  subtitle: Text(
                      'Темп.: ${d['temperature'] ?? '—'} °C\n'
                      'Влажн.: ${d['humidity'] ?? '—'} %\n'
                      'Давл.: ${(d['pressure'] != null) ? (d['pressure'] * 0.750062).toStringAsFixed(0) : '—'} мм рт. ст.'),
                ),
              ),
          ],
        );
      }, () => setState(() {})),
    );
  }
}

class PostScreen extends StatelessWidget {
  const PostScreen({super.key, required this.id, required this.api});
  final int id;
  final ApiClient api;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(),
      body: FutureBuilder(
        future: api.getPost(id),
        builder: (context, snap) {
          if (snap.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snap.hasError || !snap.hasData) {
            return Center(child: Text('Не удалось загрузить пост:\n${snap.error}'));
          }
          final p = snap.data!;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(p['title'], style: Theme.of(context).textTheme.headlineSmall),
              const SizedBox(height: 4),
              Text(p['date'], style: Theme.of(context).textTheme.bodySmall),
              const Divider(height: 24),
              Text(p['body']),
            ],
          );
        },
      ),
    );
  }
}

class LibraryItemScreen extends StatelessWidget {
  const LibraryItemScreen(
      {super.key, required this.slug, required this.title, required this.api});
  final String slug;
  final String title;
  final ApiClient api;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(title)),
      body: FutureBuilder(
        future: api.getLibraryItem(slug),
        builder: (context, snap) {
          if (snap.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snap.hasError || !snap.hasData) {
            return Center(child: Text('Ошибка загрузки:\n${snap.error}'));
          }
          final item = snap.data!;
          final parts = item['parts'] as List;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              for (final part in parts) ...[
                SelectableText((part as List).join('\n')),
                const SizedBox(height: 16),
              ],
            ],
          );
        },
      ),
    );
  }
}
