import 'package:designmate_ai/screens/cart_screen.dart';
import 'package:designmate_ai/screens/checkout.dart';
import 'package:designmate_ai/screens/product_details.dart';
import 'package:designmate_ai/screens/screens/final_screen.dart';
import 'package:flutter/material.dart';
import 'package:firebase_core/firebase_core.dart';

import 'models/product.dart';
import 'screens/splashscreen.dart';
import 'screens/loginscreen.dart';
import 'screens/homescreen.dart'; // Add this if not imported

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp();
  runApp(const DesignMateApp());
}

class DesignMateApp extends StatelessWidget {
  const DesignMateApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'DesignMate AI',
      theme: ThemeData(primarySwatch: Colors.blue),
      initialRoute: '/',
      routes: {
        '/productDetails': (context) {
          final product = ModalRoute.of(context)!.settings.arguments as Product;
          return ProductDetailsScreen(product: product);
        },
        '/': (context) => SplashScreen(),
        '/login': (context) => LoginScreen(),
        '/home': (context) => HomeScreen(),
          '/cart': (context) => const CartScreen(),
        '/checkout': (context) => const CheckoutScreen(),
        '/thankyou': (context) => const ThankYouScreen(),

      },
    );
  }
}
