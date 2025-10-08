import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:designmate_ai/screens/moodboardscreen.dart';

import 'dart:io';
import 'package:rxdart/rxdart.dart';

class HistoryScreen extends StatelessWidget {
  const HistoryScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final uid = FirebaseAuth.instance.currentUser?.uid;

    if (uid == null) {
      return const Scaffold(
        body: Center(child: Text("Please log in to view history.")),
      );
    }

    // Only moodboard history stream
    final moodboardStream = FirebaseFirestore.instance
        .collection('moodboards')
        .where('uid', isEqualTo: uid)
        .orderBy('timestamp', descending: true)
        .snapshots();

    return Scaffold(
      appBar: AppBar(title: const Text('History')),
      body: StreamBuilder<QuerySnapshot>(
        stream: moodboardStream,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          }
          if (!snapshot.hasData || snapshot.data!.docs.isEmpty) {
            return const Center(child: Text('No history found.'));
          }

          final allDocs = snapshot.data!.docs.map((doc) {
            final data = doc.data() as Map<String, dynamic>;
            data['type'] = 'moodboard'; // Add type field manually
            return data;
          }).toList();

          return ListView.builder(
            itemCount: allDocs.length,
            itemBuilder: (context, index) {
              final data = allDocs[index];
              final roomType = data['roomType'] ?? 'Unknown';
              final style = data['style'] ?? 'Unknown';
              final timestamp = (data['timestamp'] as Timestamp).toDate();
              final formattedDate =
              DateFormat.yMMMMd().add_jm().format(timestamp);

              return ListTile(
                title: Text('🪑 Moodboard: $roomType - $style'),
                subtitle: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(formattedDate),
                    if (data['furniture'] != null)
                      Text(
                        "Furniture: " +
                            (data['furniture'] as List<dynamic>)
                                .map((item) => item['name'])
                                .take(3)
                                .join(", ") +
                            (data['furniture'].length > 3 ? "..." : ""),
                        style:
                        TextStyle(fontSize: 12, color: Colors.grey[600]),
                      ),
                  ],
                ),
              );
            },
          );
        },
      ),
    );
  }
}
