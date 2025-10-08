import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' as ui;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

class ImageMeasureScreen extends StatefulWidget {
  final File imageFile;

  const ImageMeasureScreen({super.key, required this.imageFile});

  @override
  State<ImageMeasureScreen> createState() => _ImageMeasureScreenState();
}

class _ImageMeasureScreenState extends State<ImageMeasureScreen> {
  List<List<Offset>> lines = []; // Multiple measurement lines
  double? metersPerPixel;
  final TransformationController _transformationController = TransformationController();
  final GlobalKey _repaintKey = GlobalKey();

  void _addNewLine() {
    setState(() {
      lines.add([
        const Offset(100, 200),
        const Offset(250, 200),
      ]);
    });
  }

  void _setKnownWidth(double meters, double pixels) {
    setState(() {
      metersPerPixel = meters / pixels;
    });
  }

  double _calculatePixelDistance(List<Offset> line) {
    return (line[0] - line[1]).distance;
  }

  Future<void> _shareMeasurementImage() async {
    try {
      RenderRepaintBoundary boundary =
      _repaintKey.currentContext!.findRenderObject() as RenderRepaintBoundary;
      ui.Image image = await boundary.toImage(pixelRatio: 3.0);
      ByteData? byteData = await image.toByteData(format: ui.ImageByteFormat.png);
      if (byteData != null) {
        final buffer = byteData.buffer;
        final directory = await getTemporaryDirectory();
        final filePath =
            '${directory.path}/measurement_${DateTime.now().millisecondsSinceEpoch}.png';
        final file = File(filePath);
        await file.writeAsBytes(buffer.asUint8List());
        await Share.shareXFiles([XFile(file.path)], text: 'Check out this measurement!');
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error sharing image: $e')),
      );
    }
  }

  Future<ui.Image> _loadImage(File file) async {
    final data = await file.readAsBytes();
    final codec = await ui.instantiateImageCodec(data);
    final frame = await codec.getNextFrame();
    return frame.image;
  }

  void _showReferenceInputDialog(BuildContext context) {
    if (lines.isEmpty) return;
    final controllerValue = TextEditingController();
    String selectedUnit = 'm';
    final lastLine = lines.last;
    final pixelDistance = _calculatePixelDistance(lastLine);

    showDialog(
      context: context,
      builder: (context) {
        return StatefulBuilder(
          builder: (context, setDialogState) {
            return AlertDialog(
              title: const Text("Enter known real-world size"),
              content: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text("Pixel Distance: ${pixelDistance.toStringAsFixed(2)} px"),
                  TextField(
                    controller: controllerValue,
                    keyboardType: TextInputType.number,
                    decoration: const InputDecoration(labelText: "Length"),
                  ),
                  const SizedBox(height: 10),
                  DropdownButton<String>(
                    value: selectedUnit,
                    items: const [
                      DropdownMenuItem(value: 'm', child: Text("Meters")),
                      DropdownMenuItem(value: 'cm', child: Text("Centimeters")),
                    ],
                    onChanged: (value) {
                      if (value != null) {
                        setDialogState(() {
                          selectedUnit = value;
                        });
                      }
                    },
                  ),
                ],
              ),
              actions: [
                TextButton(
                  onPressed: () {
                    final raw = double.tryParse(controllerValue.text);
                    if (raw != null && pixelDistance != 0) {
                      double meters = selectedUnit == 'cm' ? raw / 100 : raw;
                      _setKnownWidth(meters, pixelDistance);
                    }
                    Navigator.pop(context);
                  },
                  child: const Text("Set"),
                ),
              ],
            );
          },
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Image Measurement")),
      body: FutureBuilder<ui.Image>(
        future: _loadImage(widget.imageFile),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());

          return InteractiveViewer(
            transformationController: _transformationController,
            minScale: 0.5,
            maxScale: 5.0,
            panEnabled: true,
            child: RepaintBoundary(
              key: _repaintKey,
              child: Stack(
                children: [
                  Positioned.fill(
                    child: Image.file(widget.imageFile, fit: BoxFit.contain),
                  ),
                  CustomPaint(
                    painter: _MultiLinePainter(lines: lines, metersPerPixel: metersPerPixel),
                    size: Size.infinite,
                  ),
                  ...lines.asMap().entries.expand((entry) {
                    int lineIndex = entry.key;
                    List<Offset> line = entry.value;
                    return List.generate(2, (pointIndex) {
                      return Positioned(
                        left: line[pointIndex].dx - 12,
                        top: line[pointIndex].dy - 12,
                        child: GestureDetector(
                          onPanUpdate: (details) {
                            setState(() {
                              lines[lineIndex][pointIndex] += details.delta;
                            });
                          },
                          child: Container(
                            width: 24,
                            height: 24,
                            decoration: const BoxDecoration(
                              shape: BoxShape.circle,
                              color: Colors.transparent,
                            ),
                            child: const Center(
                              child: CircleAvatar(radius: 2, backgroundColor: Colors.black),
                            ),
                          ),
                        ),
                      );
                    });
                  }),
                ],
              ),
            ),
          );
        },
      ),
      floatingActionButton: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          FloatingActionButton.extended(
            onPressed: _addNewLine,
            label: const Text("New Measure"),
            icon: const Icon(Icons.add),
          ),
          const SizedBox(height: 10),
          FloatingActionButton.extended(
            onPressed: () => _showReferenceInputDialog(context),
            label: const Text("Set Reference"),
            icon: const Icon(Icons.straighten),
          ),
          const SizedBox(height: 10),
          FloatingActionButton.extended(
            onPressed: _shareMeasurementImage,
            label: const Text("Share Image"),
            icon: const Icon(Icons.share),
          ),
        ],
      ),
    );
  }
}

class _MultiLinePainter extends CustomPainter {
  final List<List<Offset>> lines;
  final double? metersPerPixel;

  _MultiLinePainter({required this.lines, this.metersPerPixel});

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = Colors.red
      ..strokeWidth = 2;

    for (final line in lines) {
      if (line.length == 2) {
        canvas.drawLine(line[0], line[1], paint);

        final pixelDistance = (line[0] - line[1]).distance;
        String label = '${pixelDistance.toStringAsFixed(1)} px';

        if (metersPerPixel != null) {
          final meters = pixelDistance * metersPerPixel!;
          label = meters >= 1
              ? '${meters.toStringAsFixed(2)} m'
              : '${(meters * 100).toStringAsFixed(1)} cm';
        }

        final textPainter = TextPainter(
          text: TextSpan(
            text: label,
            style: const TextStyle(color: Colors.red, fontSize: 14),
          ),
          textDirection: TextDirection.ltr,
        );
        textPainter.layout();
        final midpoint = Offset((line[0].dx + line[1].dx) / 2, (line[0].dy + line[1].dy) / 2);
        textPainter.paint(canvas, midpoint);
      }
    }
  }

  @override
  bool shouldRepaint(CustomPainter oldDelegate) => true;
}
