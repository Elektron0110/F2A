// Клиент JSON API проекта Alexis (WebPython) для Flutter.
// Контракт эндпоинтов см. в ../api_blueprint.py (регистрируется в Site/App.py).
import 'package:dio/dio.dart';

class ApiClient {
  // Для эмулятора Android localhost сайта недоступен — используйте 10.0.2.2.
  // Для реального сервера Alexis передайте при сборке:
  //   flutter build apk --dart-define=API_BASE_URL=https://s762672.cloudpub.ru
  static const baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:5000',
  );

  final Dio _dio = Dio(BaseOptions(
    baseUrl: baseUrl,
    connectTimeout: const Duration(seconds: 8),
    receiveTimeout: const Duration(seconds: 8),
  ));

  Future<Map<String, dynamic>> getInfo() async => (await _dio.get('/api/info')).data;

  Future<List<dynamic>> getNews() async =>
      ((await _dio.get('/api/news')).data)['items'];

  /// Блог: /api/posts возвращает {"items":[...], "total":N}
  Future<List<dynamic>> getPosts({int page = 1}) async =>
      ((await _dio.get('/api/posts', queryParameters: {'page': page}))
              .data)['items'];

  Future<Map<String, dynamic>> getPost(int id) async =>
      (await _dio.get('/api/posts/$id')).data;

  /// Библиотека (/lets): список {"items":[{"slug","title"}]}
  Future<List<dynamic>> getLibrary() async =>
      ((await _dio.get('/api/library')).data)['items'];

  Future<Map<String, dynamic>> getLibraryItem(String slug) async =>
      (await _dio.get('/api/library/$slug')).data;

  /// Метеостанция: {"devices":[{"id","name","temperature","humidity","pressure"}]}
  Future<List<dynamic>> getWeather() async =>
      ((await _dio.get('/api/weather')).data)['devices'];

  /// Профиль: у гостя logged_in=false, у пользователя — данные UserInfo
  Future<Map<String, dynamic>> getProfile() async =>
      (await _dio.get('/api/profile')).data;

  Future<void> sendContact(String name, String message) =>
      _dio.post('/api/contact', data: {'name': name, 'message': message});
}
