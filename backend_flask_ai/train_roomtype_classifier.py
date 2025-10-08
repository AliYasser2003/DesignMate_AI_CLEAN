import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import joblib

FEATURES_FILE = 'roomtype_features.npy'
LABELS_FILE = 'roomtype_labels.npy'
LABELS_TXT = 'roomtype_labels.txt'
MODEL_SAVE_PATH = 'roomtype_classifier_model.pkl'

features = np.load(FEATURES_FILE)
labels = np.load(LABELS_FILE)

with open(LABELS_TXT, 'r') as f:
    unique_labels = sorted([line.strip() for line in f])

X_train, X_test, y_train, y_test = train_test_split(
    features, labels, test_size=0.2, random_state=42, stratify=labels
)

print(f"Training Logistic Regression...")
clf = LogisticRegression(max_iter=1000, random_state=42)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
print(f"\n✅ Accuracy: {accuracy_score(y_test, y_pred):.4f}")
print("Classification Report:")
print(classification_report(y_test, y_pred, target_names=unique_labels))

joblib.dump(clf, MODEL_SAVE_PATH)
print(f"✅ Model saved to {MODEL_SAVE_PATH}")
