import 'package:flutter/material.dart';
import '../models/favorites.dart';
import '../models/product.dart';

class FavoritesScreen extends StatelessWidget {
  const FavoritesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final List<Product> favorites = Favorites.items;

    return Scaffold(
      appBar: AppBar(
        title: const Text('My Favorites'),
      ),
      body: favorites.isEmpty
          ? const Center(child: Text('No favorites yet'))
          : ListView.builder(
        itemCount: favorites.length,
        itemBuilder: (ctx, index) {
          final product = favorites[index];
          return ListTile(
            leading: Image.asset(product.imageUrl, width: 60, fit: BoxFit.cover),
            title: Text(product.name),
            subtitle: Text('${product.price} EGP'),
          );
        },
      ),
    );
  }
}
