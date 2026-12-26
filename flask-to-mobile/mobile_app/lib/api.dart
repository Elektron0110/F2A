// Клиент для Flask API (Flutter).
// Слой данных: всё, что умеет сайт, доступно приложению через эти методы.
import 'package:dio/dio.dart';

class ApiClient {
  // Для эмулятора Android localhost сайта недоступен — используйте 10.0.2.2.
  // Для iOS-симулятора или веб-версии подойдёт localhost.
  static const baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:5000',
  );

  final Dio _dio = Dio(BaseOptions(
    baseUrl: baseUrl,
    connectTimeout: const Duration(seconds: 5),
  ));

  Future<Map<String, dynamic>> getProfile() async =>
      (await _dio.get('/api/profile')).data;

  Future<List<dynamic>> getProjects() async =>
      (await _dio.get('/api/projects')).data;

  Future<List<dynamic>> getPosts({int page = 1}) async =>
      ((await _dio.get('/api/posts', queryParameters: {'page': page}))
              .data)['items'];

  Future<Map<String, dynamic>> getPost(int id) async =>
      (await _dio.get('/api/posts/$id')).data;

  Future<void> sendContact(String name, String message) =>
      _dio.post('/api/contact', data: {'name': name, 'message': message});
}
