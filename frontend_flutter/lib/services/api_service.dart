import 'dart:io';
import 'dart:convert';
import 'package:http/http.dart' as http;

// Data class to hold the API response
class RecommendationResponse {
  final String? detectedRoomType;
  final String? roomStyle;
  final String? dominantColorHex;
  final List<dynamic>? recommendations;
  final String? error;

  RecommendationResponse({
    this.detectedRoomType,
    this.roomStyle,
    this.dominantColorHex,
    this.recommendations,
    this.error,
  });

  factory RecommendationResponse.fromJson(Map<String, dynamic> json) {
    return RecommendationResponse(
      detectedRoomType: json['detectedRoomType'] as String?,
      roomStyle: json['roomStyle'] as String?,
      dominantColorHex: json['dominantColorHex'] as String?,
      recommendations: json['furnitureRecommendations'] as List<dynamic>?,
      error: json['error'] as String?,
    );
  }
}

class ApiService {
  // ✅ For physical Android phone, use your computer's IP address.
  final String _baseUrl = 'http://192.168.1.2:5000';

  Future<RecommendationResponse> getRoomAnalysis(File imageFile) async {
    final url = Uri.parse('$_baseUrl/recommend');
    final request = http.MultipartRequest('POST', url);

    request.files.add(await http.MultipartFile.fromPath(
      'image',
      imageFile.path,
      filename: imageFile.path.split('/').last,
    ));

    try {
      final streamedResponse = await request.send();
      final responseBody = await streamedResponse.stream.bytesToString();

      final jsonResponse = json.decode(responseBody);

      if (streamedResponse.statusCode == 200) {
        return RecommendationResponse.fromJson(jsonResponse);
      } else {
        print('API Error: ${streamedResponse.statusCode} - $responseBody');
        return RecommendationResponse(
          error: jsonResponse['error'] ??
              'Failed with status code: ${streamedResponse.statusCode}',
        );
      }
    } catch (e) {
      print('HTTP Request Error: $e');
      if (e is SocketException) {
        return RecommendationResponse(
          error:
          'Failed to connect to API: Network issue. Check if your phone and PC are on the same Wi-Fi and if the Flask server is running at http://192.168.1.2:5000.',
        );
      } else {
        return RecommendationResponse(
          error: 'Failed to connect to API: ${e.toString()}',
        );
      }
    }
  }
}
