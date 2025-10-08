import 'dart:typed_data';
import 'dart:ui' as ui;
import 'dart:io';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:model_viewer_plus/model_viewer_plus.dart';

// Represents a single furniture item with its properties
class FurnitureItem {
  final String name;
  final String imagePath;
  final double price;
  final String category;
  final double baseDisplayWidth;
  final double baseDisplayHeight;
  final String? modelPath; // Optional path for a 3D model

  FurnitureItem({
    required this.name,
    required this.imagePath,
    required this.price,
    required this.category,
    this.baseDisplayWidth = 80.0,
    this.baseDisplayHeight = 80.0,
    this.modelPath,
  });

  // Factory constructor to create a FurnitureItem from a JSON map
  factory FurnitureItem.fromJson(Map<String, dynamic> json) {
    return FurnitureItem(
      name: json['name'],
      imagePath: json['image_path'],
      price: (json['price'] as num).toDouble(),
      category: json['category'],
      baseDisplayWidth: (json['display_width'] as num?)?.toDouble() ?? 80.0,
      baseDisplayHeight: (json['display_height'] as num?)?.toDouble() ?? 80.0,
      modelPath: json['model_path'],
    );
  }
}

// Represents a furniture item placed on the moodboard with its dynamic properties
class PlacedFurniture {
  final FurnitureItem item;
  Offset position;
  double currentScale;
  double initialScale;
  double rotationAngle;
  final int id; // Unique ID for each placed item

  PlacedFurniture({
    required this.item,
    required this.position,
    this.currentScale = 1.0,
    this.initialScale = 1.0,
    this.rotationAngle = 0.0,
    required this.id,
  });
}

class MoodboardScreen extends StatefulWidget {
  final File? roomImageFile; // The image file of the room
  final Uint8List? roomImageBytes; // Optional: raw bytes of the room image
  final String detectedRoomType;
  final String roomStyle;
  final List<String> dominantColorHexes; // Changed to a List of hex colors
  final List<dynamic> furnitureRecommendationsJson;
  final VoidCallback onBackToHome; // Callback to return to the home screen

  const MoodboardScreen({
    super.key,
    this.roomImageFile,
    this.roomImageBytes,
    required this.detectedRoomType,
    required this.roomStyle,
    required this.dominantColorHexes, // Made required
    required this.furnitureRecommendationsJson,
    required this.onBackToHome, // Make this parameter required
  });

  @override
  State<MoodboardScreen> createState() => _MoodboardScreenState();
}

class _MoodboardScreenState extends State<MoodboardScreen> {
  // GlobalKey to capture the moodboard layout for image export
  final GlobalKey _roomLayoutKey = GlobalKey();
  List<PlacedFurniture> _placedFurniture = [
  ]; // List of furniture items placed on the board
  List<FurnitureItem> _parsedRecommendations = [
  ]; // Parsed furniture recommendations
  int? selectedItemId; // ID of the currently selected furniture item for manipulation

  double boardWidthMeters = 4.0; // Initial width of the moodboard in meters
  double boardHeightMeters = 4.0; // Initial height of the moodboard in meters

  @override
  void initState() {
    super.initState();
    // Parse the incoming JSON recommendations into FurnitureItem objects
    _parsedRecommendations = widget.furnitureRecommendationsJson
        .map((json) {
      final item = FurnitureItem.fromJson(json);
      // DEBUG PRINT: Check the modelPath for each item
      debugPrint(
          'Parsed Furniture Item: ${item.name}, Model Path: ${item.modelPath}');
      return item;
    })
        .toList();
    // Save the moodboard data to Firestore when the screen initializes
    _saveMoodboardToFirestore();
  }


  Future<void> _shareMoodboardImage() async {
    try {
      RenderRepaintBoundary boundary = _roomLayoutKey.currentContext!.findRenderObject() as RenderRepaintBoundary;
      ui.Image image = await boundary.toImage(pixelRatio: 7.0);
      ByteData? byteData = await image.toByteData(format: ui.ImageByteFormat.png);
      Uint8List pngBytes = byteData!.buffer.asUint8List();

      final directory = await getTemporaryDirectory();
      final filePath = '${directory.path}/moodboard_share_${DateTime.now().millisecondsSinceEpoch}.png';
      final file = File(filePath);
      await file.writeAsBytes(pngBytes);

      await Share.shareXFiles([XFile(file.path)], text: 'Check out my moodboard!');
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Failed to share: $e')),
      );
    }
  }

  // Saves the current moodboard configuration to Firestore
  Future<void> _saveMoodboardToFirestore() async {
    final uid = FirebaseAuth.instance.currentUser?.uid;
    if (uid == null) {
      // Handle case where user is not logged in
      debugPrint('User not logged in, cannot save moodboard to Firestore.');
      return;
    }

    // Convert furniture items to a list of maps for Firestore
    final List<Map<String, dynamic>> furnitureItems = _parsedRecommendations
        .map((item) =>
    {
      'name': item.name,
      'category': item.category,
      'imagePath': item.imagePath,
      'price': item.price,
    })
        .toList();

    Future<void> _saveMoodboardToFirestore() async {
      final uid = FirebaseAuth.instance.currentUser?.uid;
      if (uid == null) {
        debugPrint('User not logged in, cannot save moodboard to Firestore.');
        return;
      }

      // ... (rest of the code)

      try {
        await FirebaseFirestore.instance.collection('moodboards').add({
          // ... (your data here)
        });
        debugPrint('Moodboard saved to Firestore successfully!');
      } catch (e) { // <-- FIND THIS LINE
        debugPrint('Error saving moodboard to Firestore: $e');
      }
    }
  }

  // Resets the scale and rotation of the currently selected item
  void _resetSelectedItem() {
    if (selectedItemId == null) return;
    final index = _placedFurniture.indexWhere((e) => e.id == selectedItemId);
    if (index != -1) {
      setState(() {
        _placedFurniture[index] = PlacedFurniture(
          item: _placedFurniture[index].item,
          position: _placedFurniture[index].position,
          id: _placedFurniture[index].id,
          currentScale: 1.0,
          // Reset scale
          initialScale: 1.0,
          // Reset initial scale
          rotationAngle: 0.0, // Reset rotation
        );
      });
    }
  }

  // Zooms the selected item in or out
  void _zoomSelected(double scaleDelta) {
    if (selectedItemId == null) return;
    setState(() {
      final item = _placedFurniture.firstWhere((e) => e.id == selectedItemId);
      // Clamp the scale to a reasonable range
      item.currentScale = (item.currentScale + scaleDelta).clamp(0.5, 3.0);
      item.initialScale =
          item.currentScale; // Update initial scale for next gesture
    });
  }

  // Rotates the selected item clockwise
  void _rotateSelected() {
    if (selectedItemId == null) return;
    setState(() {
      final item = _placedFurniture.firstWhere((e) => e.id == selectedItemId);
      item.rotationAngle += 0.2; // Rotate by 0.2 radians
    });
  }

  // Rotates the selected item counter-clockwise
  void _rotateLeftSelected() {
    if (selectedItemId == null) return;
    setState(() {
      final item = _placedFurniture.firstWhere((e) => e.id == selectedItemId);
      item.rotationAngle -= 0.2; // Rotate by -0.2 radians
    });
  }

  // Fetches AI-generated room layouts from the backend
  void _fetchAiLayouts() async {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (_) =>
      const AlertDialog(
        content: Row(
          children: [
            CircularProgressIndicator(),
            SizedBox(width: 20),
            Text("Generating layouts..."),
          ],
        ),
      ),
    );

    try {
      final response = await http.post(
        Uri.parse('http://192.168.1.2:5000/ai-layouts'),


        headers: {"Content-Type": "application/json"},
        body: json.encode({
          "roomType": widget.detectedRoomType,
          "roomStyle": widget.roomStyle,
        }),
      );
      Navigator.pop(context); // Close loading dialog
      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final List<String> urls = List<String>.from(data['images']);
        _showLayoutGallery(urls); // Show the fetched layouts in a gallery
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
              content: Text("Failed to load layouts: ${response.statusCode}")),
        );
      }
    } catch (e) {
      Navigator.pop(context); // Close loading dialog
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error fetching layouts: $e")),
      );
    }
  }

  // Displays the AI-generated layouts in a dialog gallery
  void _showLayoutGallery(List<String> imageUrls) {
    if (imageUrls.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text(
            "No AI layouts available for this room type and style.")),
      );
      return;
    }

    int currentIndex = 0;
    showDialog(
      context: context,
      builder: (context) {
        return StatefulBuilder(
          builder: (context, setState) {
            return AlertDialog(
              contentPadding: const EdgeInsets.all(10),
              content: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Display the current image from the list
                  Image.network('http://192.168.1.2:5000${imageUrls[currentIndex]}'),



                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      // Button to go to the previous image
                      IconButton(
                        icon: const Icon(Icons.arrow_back),
                        onPressed: currentIndex > 0
                            ? () => setState(() => currentIndex--)
                            : null, // Disable if at the first image
                      ),
                      // Button to go to the next image
                      IconButton(
                        icon: const Icon(Icons.arrow_forward),
                        onPressed: currentIndex < imageUrls.length - 1
                            ? () => setState(() => currentIndex++)
                            : null, // Disable if at the last image
                      ),
                    ],
                  )
                ],
              ),
            );
          },
        );
      },
    );
  }

  // Shows a 3D model of a furniture item in a dialog
  void _show3DModel(BuildContext context, String modelPath) {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        content: SizedBox(
          width: 300,
          height: 300,
          child: ModelViewer(
            src: modelPath,
            alt: '3D furniture model',
            autoRotate: true,
            cameraControls: true,
            backgroundColor: Colors.transparent,
          ),
        ),
      ),
    );
  }


  // Shows a dialog to allow the user to set the moodboard dimensions
  void _showBoardSizeDialog() {
    final TextEditingController widthController =
    TextEditingController(text: boardWidthMeters.toString());
    final TextEditingController heightController =
    TextEditingController(text: boardHeightMeters.toString());

    showDialog(
      context: context,
      builder: (context) =>
          AlertDialog(
            title: const Text("Set Moodboard Size (in meters)"),
            content: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                TextField(
                  controller: widthController,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: "Width (m)"),
                ),
                TextField(
                  controller: heightController,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(labelText: "Height (m)"),
                ),
              ],
            ),
            actions: [
              TextButton(
                onPressed: () {
                  setState(() {
                    // Update board dimensions, provide fallback if parsing fails
                    boardWidthMeters =
                        double.tryParse(widthController.text) ??
                            boardWidthMeters;
                    boardHeightMeters =
                        double.tryParse(heightController.text) ??
                            boardHeightMeters;
                  });
                  Navigator.pop(context); // Close the dialog
                },
                child: const Text("Apply"),
              )
            ],
          ),
    );
  }


  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF9F7F3),
      appBar: AppBar(
        // Leading back button that uses the onBackToHome callback
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () {
            widget
                .onBackToHome(); // Use the callback to switch back to Home tab
          },
        ),
        backgroundColor: const Color(0xFFDBCFC4),
        title: const Text("Moodboard"),
        actions: [
          IconButton(
            onPressed: _showBoardSizeDialog,
            icon: const Icon(Icons.aspect_ratio),
          ),

          IconButton(
            onPressed: _shareMoodboardImage,
            icon: const Icon(Icons.share),
            tooltip: 'Share Moodboard',
          ),
        ],

      ),
      body: SingleChildScrollView(
        child: Column(
          children: [
            // Button to generate AI layouts
            ElevatedButton(
              onPressed: _fetchAiLayouts,
              child: const Text("Generate Layouts"),
            ),
            // Display the room image if available
            if (widget.roomImageBytes != null || widget.roomImageFile != null)
              Container(
                width: double.infinity,
                height: 240,
                margin: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(color: Colors.black26),
                ),
                child: ClipRRect(
                  borderRadius: BorderRadius.circular(16),
                  child: widget.roomImageBytes != null
                      ? Image.memory(widget.roomImageBytes!, fit: BoxFit.cover)
                      : Image.file(widget.roomImageFile!, fit: BoxFit.cover),
                ),
              ),
            // Display room details (type, style, dominant color)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text("Room Type: ${widget.detectedRoomType}",
                      style: const TextStyle(
                          fontSize: 16, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 6),
                  Text("Room Style: ${widget.roomStyle}",
                      style: const TextStyle(
                          fontSize: 16, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 6),
                  Row(
                    crossAxisAlignment: CrossAxisAlignment.center,
                    children: [
                      const Text("Dominant Colors:",
                          style: TextStyle(
                              fontSize: 16, fontWeight: FontWeight.bold)),
                      const SizedBox(width: 8),
                      // Display multiple dominant color circles
                      Wrap(
                        spacing: 8.0, // Space between color circles
                        runSpacing: 4.0, // Space between rows of color circles
                        children: widget.dominantColorHexes.map((hexColor) {
                          return Container(
                            width: 24,
                            height: 24,
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              color: Color(int.parse(
                                  hexColor.replaceFirst('#', '0xff'))),
                              border: Border.all(color: Colors.black26),
                            ),
                          );
                        }).toList(),
                      ),
                    ],
                  ),
                ],
              ),
            ),
            const SizedBox(height: 12),
            // Controls for manipulating selected furniture items
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                IconButton(onPressed: () => _zoomSelected(0.1),
                    icon: const Icon(Icons.zoom_in)),
                IconButton(onPressed: () => _zoomSelected(-0.1),
                    icon: const Icon(Icons.zoom_out)),
                IconButton(onPressed: _rotateSelected,
                    icon: const Icon(Icons.rotate_right)),
                IconButton(onPressed: _rotateLeftSelected,
                    icon: const Icon(Icons.rotate_left)),
                IconButton(onPressed: _resetSelectedItem,
                    icon: const Icon(Icons.refresh)),
              ],
            ),
            // DragTarget area where furniture items can be dropped and manipulated
            DragTarget<FurnitureItem>(
              onAcceptWithDetails: (details) {
                // Calculate the local position where the item was dropped
                final box = _roomLayoutKey.currentContext
                    ?.findRenderObject() as RenderBox?;
                if (box == null) return;
                final local = box.globalToLocal(details.offset);
                setState(() {
                  // Add the new furniture item to the placed list
                  _placedFurniture.add(PlacedFurniture(
                    item: details.data,
                    position: local,
                    id: DateTime
                        .now()
                        .millisecondsSinceEpoch, // Unique ID
                  ));
                });
              },
              builder: (context, candidate, rejected) =>
                  SingleChildScrollView(
                    scrollDirection: Axis.vertical,
                    child: Center(
                      child: ConstrainedBox(
                        constraints: BoxConstraints(
                          minHeight: boardHeightMeters * 100 + 200,
                          // Ensure enough height for scrolling
                          minWidth: boardWidthMeters * 100 +
                              200, // Ensure enough width for scrolling
                        ),
                        child: Container(
                          width: boardWidthMeters * 100,
                          // Set explicit width for the moodboard area
                          height: boardHeightMeters * 100,
                          // Set explicit height for the moodboard area
                          margin: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: const Color(0xFFF5F5DC),
                            // Beige background
                            border: Border.all(color: const Color(0xFF656565)),
                            // Grey border
                            borderRadius: BorderRadius.circular(16),
                          ),
                          child: ClipRRect(
                            borderRadius: BorderRadius.circular(16),
                            child: RepaintBoundary(
                              key: _roomLayoutKey,
                              // Key for capturing the image
                              child: Stack(
                                children: [
                                  // Background color of the moodboard
                                  Positioned.fill(
                                    child: Container(
                                        color: const Color(0xFFF5F5DC)),
                                  ),
                                  // Render all placed furniture items
                                  for (final placedItem in _placedFurniture)
                                    Positioned(
                                      left: placedItem.position.dx,
                                      top: placedItem.position.dy,
                                      child: GestureDetector(
                                        onTap: () {
                                          setState(() =>
                                          selectedItemId = placedItem.id);

                                        },
                                        onScaleUpdate: (details) {
                                          if (selectedItemId != placedItem.id)
                                            return;
                                          setState(() {
                                            // Update scale based on pinch gesture
                                            placedItem.currentScale =
                                                (placedItem.initialScale *
                                                    details.scale).clamp(
                                                    0.5, 2.5);
                                          });
                                        },
                                        onScaleEnd: (_) {
                                          if (selectedItemId != placedItem.id)
                                            return;
                                          setState(() {
                                            placedItem.initialScale =
                                                placedItem.currentScale;
                                          });
                                        },
                                        child: Draggable<PlacedFurniture>(
                                          data: placedItem,
                                          // Data to be dragged
                                          feedback: Transform.scale(
                                            scale: placedItem.currentScale,
                                            child: Transform.rotate(
                                              angle: placedItem.rotationAngle,
                                              // When re-dragging, show the actual image
                                              child: Image.asset(
                                                placedItem.item.imagePath,
                                                width: placedItem.item
                                                    .baseDisplayWidth,
                                                height: placedItem.item
                                                    .baseDisplayHeight,
                                                fit: BoxFit.contain,
                                              ),
                                            ),
                                          ),
                                          childWhenDragging: const SizedBox
                                              .shrink(),
                                          // Hide original when dragging
                                          child: Transform(
                                            transform: Matrix4.identity()
                                              ..scale(placedItem.currentScale)
                                              ..rotateZ(
                                                  placedItem.rotationAngle),
                                            alignment: Alignment.center,
                                            // On the moodboard, show the actual image
                                            child: Image.asset(
                                              placedItem.item.imagePath,
                                              width: placedItem.item
                                                  .baseDisplayWidth,
                                              height: placedItem.item
                                                  .baseDisplayHeight,
                                              fit: BoxFit.contain,
                                            ),
                                          ),
                                          onDraggableCanceled: (velocity,
                                              offset) {
                                            // Update position after drag ends
                                            final box = _roomLayoutKey
                                                .currentContext
                                                ?.findRenderObject()
                                            as RenderBox?;
                                            if (box == null ||
                                                offset.dx.isNaN ||
                                                offset.dy.isNaN) return;
                                            final local = box.globalToLocal(
                                                offset);
                                            setState(() {
                                              placedItem.position = Offset(
                                                local.dx.clamp(0,
                                                    box.size.width -
                                                        (placedItem.item
                                                            .baseDisplayWidth *
                                                            placedItem
                                                                .currentScale)),
                                                // Clamp to board width
                                                local.dy.clamp(0,
                                                    box.size.height -
                                                        (placedItem.item
                                                            .baseDisplayHeight *
                                                            placedItem
                                                                .currentScale)), // Clamp to board height
                                              );
                                            });
                                          },
                                        ),
                                      ),
                                    ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
            ),
            // Horizontal list of furniture recommendations for dragging (using LongPressDraggable for better scrolling)
            SizedBox(
              height: 100,
              child: ListView.builder(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 12),
                itemCount: _parsedRecommendations.length,
                itemBuilder: (context, index) {
                  final item = _parsedRecommendations[index];
                  return Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 6),
                    child: ClipRRect(
                      borderRadius: BorderRadius.circular(12),
                      child: Container(
                        width: 80,
                        height: 80,
                        color: Colors.white,
                        padding: const EdgeInsets.all(6),
                        child: Stack(
                          children: [
                            // ✅ Wrap only the image with LongPressDraggable
                            LongPressDraggable<FurnitureItem>(
                              data: item,
                              feedback: Image.asset(
                                item.imagePath,
                                width: item.baseDisplayWidth,
                                height: item.baseDisplayHeight,
                                fit: BoxFit.contain,
                              ),
                              child: Image.asset(
                                item.imagePath,
                                fit: BoxFit.contain,
                                width: 80,
                                height: 80,
                              ),
                            ),

                            // ✅ Separate cube icon (not draggable)
                            if (item.modelPath != null)
                              Positioned(
                                top: 2,
                                right: 2,
                                child: GestureDetector(
                                  onTap: () {
                                    _show3DModel(context, item.modelPath!);
                                  },
                                  child: Container(
                                    padding: const EdgeInsets.all(4),
                                    decoration: BoxDecoration(
                                      color: Colors.white.withOpacity(0.8),
                                      shape: BoxShape.circle,
                                    ),
                                    child: const Icon(Icons.threed_rotation, size: 20, color: Colors.blueGrey),
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                    ),
                  );

                },
              ),
            ),
            const SizedBox(height: 20),
          ],
        ),
      ),
      // Floating Action Button as a DragTarget for deleting placed furniture
      floatingActionButton: DragTarget<PlacedFurniture>(
        onWillAccept: (data) => true, // Accept any PlacedFurniture item
        onAccept: (item) {
          // Remove the item from the list when dropped on the delete area
          setState(() {
            _placedFurniture.removeWhere((e) => e.id == item.id);
            if (selectedItemId == item.id)
              selectedItemId = null; // Deselect if deleted
          });
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text("Deleted: ${item.item.name}")),
          );
        },
        builder: (context, candidateData, rejectedData) =>
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.red.withOpacity(0.8),
                // Red transparent background
                shape: BoxShape.circle,
                boxShadow: const [
                  BoxShadow(blurRadius: 6, color: Colors.black26)
                ],
              ),
              child: const Icon(
                  Icons.delete, color: Colors.white, size: 32), // Delete icon
            ),
      ),
    );
  }
}