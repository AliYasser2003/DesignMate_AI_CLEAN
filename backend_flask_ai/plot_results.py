import matplotlib.pyplot as plt

# Before loop
train_accuracies = []
val_accuracies = []  # optional, if you have validation set

for epoch in range(num_epochs):
    # ... your training code ...

    # After evaluating on train data each epoch
    train_accuracy = accuracy_score(y_train, model.predict(X_train))
    train_accuracies.append(train_accuracy)

    # Optional: Validation
    # val_accuracy = accuracy_score(y_val, model.predict(X_val))
    # val_accuracies.append(val_accuracy)

# ✅ Save to file
np.save('train_accuracies.npy', train_accuracies)
