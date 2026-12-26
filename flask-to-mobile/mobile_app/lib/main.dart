// Главный экран приложения: вкладки повторяют разделы сайта.
import 'package:flutter/material.dart';
import 'api.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Мой сайт',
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Мой личный сайт')),
      body: IndexedStack(
        index: _tab,
        children: [
          _buildProfile(),
          _buildPostsList(),
          _buildProjectsList(),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.person), label: 'Профиль'),
          NavigationDestination(icon: Icon(Icons.article), label: 'Блог'),
          NavigationDestination(icon: Icon(Icons.folder), label: 'Проекты'),
        ],
      ),
    );
  }

  // Экран "Профиль" — данные из /api/profile
  Widget _buildProfile() => FutureBuilder(
        future: _api.getProfile(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator());
          final p = snap.data!;
          return ListView(
            children: [
              const SizedBox(height: 24),
              CircleAvatar(radius: 48, backgroundImage: NetworkImage(p['avatar_url'])),
              const SizedBox(height: 12),
              Center(child: Text(p['name'], style: Theme.of(context).textTheme.headlineSmall)),
              Center(child: Text(p['bio'])),
              const Divider(height: 32),
              ListTile(leading: const Icon(Icons.email), title: Text(p['contacts']['email'])),
              ListTile(leading: const Icon(Icons.send), title: Text(p['contacts']['telegram'])),
            ],
          );
        },
      );

  // Экран "Блог" — список из /api/posts, открытие поста из /api/posts/<id>
  Widget _buildPostsList() => FutureBuilder(
        future: _api.getPosts(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator());
          final posts = snap.data as List;
          return ListView.separated(
            itemCount: posts.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, i) => ListTile(
              title: Text(posts[i]['title']),
              subtitle: Text(posts[i]['date']),
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => PostScreen(id: posts[i]['id'], api: _api)),
              ),
            ),
          );
        },
      );

  // Экран "Проекты" — данные из /api/projects
  Widget _buildProjectsList() => FutureBuilder(
        future: _api.getProjects(),
        builder: (context, snap) {
          if (!snap.hasData) return const Center(child: CircularProgressIndicator());
          final projects = snap.data as List;
          return ListView(
            children: [for (final pr in projects)
              Card(
                margin: const EdgeInsets.all(8),
                child: ListTile(
                  leading: const Icon(Icons.folder_open),
                  title: Text(pr['title']),
                  subtitle: Text(pr['description']),
                ),
              )],
          );
        },
      );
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
          if (!snap.hasData) return const Center(child: CircularProgressIndicator());
          final post = snap.data!;
          return Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(post['title'], style: Theme.of(context).textTheme.headlineSmall),
                Text(post['date'], style: Theme.of(context).textTheme.bodySmall),
                const SizedBox(height: 16),
                Expanded(child: SingleChildScrollView(child: Text(post['body']))),
              ],
            ),
          );
        },
      ),
    );
  }
}
