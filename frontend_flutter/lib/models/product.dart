class Product {
  final String id;
  final String name;
  final String subtitle;
  final String imageUrl;
  final double price;
  final String category;
  final int stock;
  final String description;
  final String? modelPath;


  Product({
    required this.id,
    required this.name,
    required this.subtitle,
    required this.imageUrl,
    required this.price,
    required this.category,
    required this.stock,
    required this.description,
    this.modelPath,
  });
}
