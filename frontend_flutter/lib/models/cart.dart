import 'product.dart';

class Cart {
  static final List<Product> _items = [];

  static List<Product> get items => _items;

  static void addToCart(Product product) {
    _items.add(product);
  }

  static void removeFromCart(Product product) {
    _items.remove(product);
  }

  static void clearCart() {
    _items.clear();
  }

  static double get totalPrice {
    return _items.fold(0.0, (sum, item) => sum + item.price);
  }
}
