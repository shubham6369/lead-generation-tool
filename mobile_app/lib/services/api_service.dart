import 'dart:async';
import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/lead.dart';

class ApiService {
  String baseUrl;

  ApiService({this.baseUrl = 'http://10.0.2.2:5000'}); // Default to Android emulator host IP

  // Start search request
  Future<List<Lead>> startSearch(String query, int qty, {Function(String msg, double pct, int count)? onProgress}) async {
    final client = http.Client();
    bool isCompleted = false;
    Timer? pollTimer;

    try {
      // Start polling in parallel if a progress callback is provided
      if (onProgress != null) {
        pollTimer = Timer.periodic(const Duration(milliseconds: 800), (timer) async {
          if (isCompleted) {
            timer.cancel();
            return;
          }
          try {
            final progressRes = await http.get(Uri.parse('$baseUrl/progress'));
            if (progressRes.statusCode == 200) {
              final progressData = jsonDecode(progressRes.body);
              final msg = progressData['msg']?.toString() ?? 'Searching...';
              final pct = double.tryParse(progressData['pct']?.toString() ?? '0') ?? 0.0;
              final count = int.tryParse(progressData['count']?.toString() ?? '0') ?? 0;
              onProgress(msg, pct, count);
            }
          } catch (_) {
            // Ignore polling network errors to keep searching smooth
          }
        });
      }

      // Send the POST request to start search
      final response = await client.post(
        Uri.parse('$baseUrl/search'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'query': query,
          'qty': qty,
        }),
      ).timeout(const Duration(minutes: 5));

      isCompleted = true;
      pollTimer?.cancel();

      if (response.statusCode == 200) {
        final Map<String, dynamic> data = jsonDecode(response.body);
        final List<dynamic> leadsJson = data['leads'] ?? [];
        return leadsJson.map((json) => Lead.fromJson(json)).toList();
      } else {
        final Map<String, dynamic> errData = jsonDecode(response.body);
        throw Exception(errData['error'] ?? 'Server returned status code ${response.statusCode}');
      }
    } catch (e) {
      isCompleted = true;
      pollTimer?.cancel();
      rethrow;
    } finally {
      client.close();
    }
  }

  // Fetch current progress directly
  Future<Map<String, dynamic>> fetchProgress() async {
    final response = await http.get(Uri.parse('$baseUrl/progress'));
    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to load progress');
    }
  }
}
