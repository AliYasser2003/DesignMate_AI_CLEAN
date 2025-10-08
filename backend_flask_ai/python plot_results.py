import numpy as np
import joblib
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns

# Load test features and labels
X_test = np.load('roomtype_features.npy')  # or your test features file
y_true = np.load('roomtype_labels.npy')    # true labels

# Load trained model
model = joblib.load('roomtype_classifier_model.pkl')

# Predict
y_pred = model.predict(X_test)

# Metrics
acc = accuracy_score(y_true, y_pred)
print(f"Accuracy: {acc:.4f}")
print("Classification Report:")
print(classification_report(y_true, y_pred))

# Confusion Matrix plot
cm = confusion_matrix(y_true, y_pred)

plt.figure(figsize=(8,6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
plt.title(f'Room Type Confusion Matrix\nAccuracy: {acc:.4f}')
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.savefig('roomtype_confusion_matrix.png')
plt.show()
