import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'dart:io';
import 'dart:typed_data';

class ImageInputScreen extends StatefulWidget {
  ImageInputScreen({Key? key}) : super(key: key);

  @override
  State<ImageInputScreen> createState() => _ImageInputScreenState();
}

class _ImageInputScreenState extends State<ImageInputScreen> {
  final ImagePicker _picker = ImagePicker();

  Future<void> _pickImage() async {
    final XFile? pickedFile = await _picker.pickImage(source: ImageSource.gallery);

    if (pickedFile != null) {
      if (kIsWeb) {
        Uint8List bytes = await pickedFile.readAsBytes();
        Navigator.pushReplacementNamed(context, '/home', arguments: bytes);
      } else {
        File imageFile = File(pickedFile.path);
        Navigator.pushReplacementNamed(context, '/home', arguments: imageFile);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Upload Room Photo')),
      body: Center(
        child: ElevatedButton(
          onPressed: _pickImage,
          child: const Text('Select Image from Gallery'),
        ),
      ),
    );
  }
}