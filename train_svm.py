import pandas as pd
import numpy as np
from sklearn import svm
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import joblib

# 1. Load the data
df = pd.read_csv('gestures.csv', names=['label', 'value'])

# 2. Feature Engineering (Windowing)
# We group 10 readings together to find the "Pattern"
window_size = 10
features = []
labels = []

for i in range(0, len(df) - window_size, window_size):
    window = df['value'].iloc[i:i+window_size]
    
    # CALCULATE 3 FEATURES
    mean_val = np.mean(window)
    std_val = np.std(window)
    max_val = np.max(window) # The 3rd feature
    
    features.append([mean_val, std_val, max_val])
    labels.append(df['label'].iloc[i])

X = np.array(features)
y = np.array(labels)

# 3. Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Train the SVM
# We use RBF kernel because human movement is non-linear
model = svm.SVC(kernel='rbf', gamma='auto', C=1.0)
model.fit(X_train, y_train)

# 5. Accuracy Check
y_pred = model.predict(X_test)
print("--- Confusion Matrix ---")
print(confusion_matrix(y_test, y_pred))
print("\n--- Classification Report ---")
print(classification_report(y_test, y_pred))

# 6. Save the model for the exhibition
joblib.dump(model, 'gesture_model.pkl')
print("\nModel saved as gesture_model.pkl")