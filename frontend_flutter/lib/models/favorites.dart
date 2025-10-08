import 'product.dart';

class Favorites {
  static final List<Product> _favorites = [];

  static List<Product> get items => _favorites;

  static void add(Product product) {
    if (!_favorites.contains(product)) {
      _favorites.add(product);
    }
  }

  static void remove(Product product) {
    _favorites.remove(product);
  }

  static bool isFavorite(Product product) {
    return _favorites.contains(product);
  }
}
