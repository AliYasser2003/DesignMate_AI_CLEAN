import 'package:flutter/material.dart';

class CheckoutScreen extends StatefulWidget {
  const CheckoutScreen({super.key});

  @override
  State<CheckoutScreen> createState() => _CheckoutScreenState();
}

class _CheckoutScreenState extends State<CheckoutScreen> {
  String selectedDelivery = 'Scheduled Delivery';
  bool installation = true;

  // Editable payment info
  String cardNumber = "**** **** **** 4747";
  String cardName = "Mohanad Nassef";
  String cardExpiry = "07/21";

  // Editable delivery info
  String deliveryTitle = "4747 4747 4747 4747";
  String deliverySubtitle = "Mohanad Nassef\nAli Yasser\n07/21";

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF5F2FA),
      appBar: AppBar(
        backgroundColor: const Color(0xFFDAA786),
        centerTitle: true,
        title: const Text('Checkout', style: TextStyle(color: Colors.white)),
        iconTheme: const IconThemeData(color: Colors.white),
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _sectionTitle("Payment Method", onChange: _showEditPaymentDialog),
            const SizedBox(height: 8),
            _paymentCard(),

            const SizedBox(height: 20),
            _sectionTitle("Delivery Address", onChange: _showEditDeliveryDialog),
            const SizedBox(height: 8),
            _infoBox(
              title: deliveryTitle,
              subtitle: deliverySubtitle,
              icon: Icons.location_on,
            ),

            const SizedBox(height: 20),
            _sectionTitle("Delivery Options"),
            const SizedBox(height: 8),
            _deliveryOption("I'll pick it up myself"),
            _deliveryOption("Scheduled Delivery"),

            const SizedBox(height: 20),
            _sectionTitle("Installation Service"),
            const SizedBox(height: 8),
            Row(
              children: [
                const Text("Add installation service?", style: TextStyle(fontSize: 16)),
                const Spacer(),
                Switch(
                  value: installation,
                  onChanged: (value) => setState(() => installation = value),
                  activeColor: const Color(0xFFDAA786),
                )
              ],
            ),

            const SizedBox(height: 30),
            _summary(),

            const SizedBox(height: 20),

            // DISCARD above USE THIS CARD
            TextButton(
              onPressed: () {
                Navigator.pop(context);
              },
              child: const Text("DISCARD", style: TextStyle(color: Colors.red)),
            ),

            const SizedBox(height: 10),

            ElevatedButton(
              onPressed: () {
                Navigator.pushNamed(context, '/thankyou');
              },
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFFDAA786),
                minimumSize: const Size(double.infinity, 55),
                shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12)),
              ),
              child: const Text(
                'USE THIS CARD',
                style: TextStyle(fontSize: 18, color: Colors.white),
              ),
            ),
          ],
        ),
      ),
    );
  }

  // === Helper widgets ===

  Widget _sectionTitle(String title, {VoidCallback? onChange}) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(title,
            style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        if (onChange != null)
          TextButton(
            onPressed: onChange,
            child: const Text("CHANGE",
                style: TextStyle(color: Color(0xFFDAA786))),
          )
      ],
    );
  }

  Widget _paymentCard() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: _cardBoxDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.credit_card, color: Color(0xFFDAA786), size: 40),
          const SizedBox(height: 10),
          Text(cardNumber,
              style: const TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF8B4513))),
          const SizedBox(height: 4),
          Text("Name on card: $cardName",
              style: const TextStyle(fontSize: 14, color: Color(0xFFA47148))),
          const SizedBox(height: 4),
          Text("Expiry: $cardExpiry",
              style: const TextStyle(fontSize: 14, color: Color(0xFFA47148))),
        ],
      ),
    );
  }

  Widget _infoBox({required String title, required String subtitle, required IconData icon}) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: _cardBoxDecoration(),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: const Color(0xFFDAA786), size: 28),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(title,
                    style: const TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                        color: Color(0xFF8B4513))),
                const SizedBox(height: 4),
                Text(subtitle,
                    style: const TextStyle(fontSize: 14, color: Color(0xFFA47148))),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _deliveryOption(String label) {
    return RadioListTile<String>(
      title: Text(label),
      value: label,
      groupValue: selectedDelivery,
      onChanged: (value) => setState(() => selectedDelivery = value!),
      activeColor: const Color(0xFFDAA786),
    );
  }

  Widget _summary() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: const [
        Text("Stylish Indian Modern Sofa",
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.w500)),
        SizedBox(height: 4),
        Text("Sofa is a modern sectional sofa with a light tone.",
            style: TextStyle(color: Color(0xFFA47148))),
        SizedBox(height: 10),
        Align(
          alignment: Alignment.centerRight,
          child: Text("700 USD",
              style: TextStyle(
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF8B4513))),
        )
      ],
    );
  }

  BoxDecoration _cardBoxDecoration() {
    return BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(16),
      boxShadow: [
        BoxShadow(
          color: Colors.grey.withOpacity(0.1),
          blurRadius: 10,
          offset: const Offset(0, 4),
        )
      ],
    );
  }

  // === Dialogs ===

  void _showEditPaymentDialog() {
    final cardNumberController = TextEditingController(text: cardNumber);
    final cardNameController = TextEditingController(text: cardName);
    final cardExpiryController = TextEditingController(text: cardExpiry);

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text("Edit Payment Method"),
        content: SingleChildScrollView(
          child: Column(
            children: [
              TextField(
                controller: cardNumberController,
                decoration: const InputDecoration(labelText: "Card Number"),
              ),
              TextField(
                controller: cardNameController,
                decoration: const InputDecoration(labelText: "Name on Card"),
              ),
              TextField(
                controller: cardExpiryController,
                decoration: const InputDecoration(labelText: "Expiry"),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text("Cancel"),
          ),
          ElevatedButton(
            onPressed: () {
              setState(() {
                cardNumber = cardNumberController.text;
                cardName = cardNameController.text;
                cardExpiry = cardExpiryController.text;
              });
              Navigator.pop(context);
            },
            child: const Text("Save"),
          )
        ],
      ),
    );
  }

  void _showEditDeliveryDialog() {
    final titleController = TextEditingController(text: deliveryTitle);
    final subtitleController = TextEditingController(text: deliverySubtitle);

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text("Edit Delivery Address"),
        content: SingleChildScrollView(
          child: Column(
            children: [
              TextField(
                controller: titleController,
                decoration: const InputDecoration(labelText: "Title"),
              ),
              TextField(
                controller: subtitleController,
                maxLines: 3,
                decoration: const InputDecoration(labelText: "Details"),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text("Cancel"),
          ),
          ElevatedButton(
            onPressed: () {
              setState(() {
                deliveryTitle = titleController.text;
                deliverySubtitle = subtitleController.text;
              });
              Navigator.pop(context);
            },
            child: const Text("Save"),
          )
        ],
      ),
    );
  }
}
