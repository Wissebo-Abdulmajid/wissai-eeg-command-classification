"""Legacy Streamlit demo entrypoint.

The preferred productionised app entrypoint is app/streamlit_app.py. This file
is preserved for comparison with the original demo behaviour.
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from tensorflow.keras.models import load_model
from sklearn.metrics import classification_report, confusion_matrix

# -------------------------
# Load Model and Test Data
# -------------------------
MODEL_PATH = "models/best_cnn_lstm_model.keras"
X_TEST_PATH = "models/X_test_real.npy"
Y_TEST_PATH = "models/y_test_real.npy"
LABELS_PATH = "models/label_classes.npy"

model = load_model(MODEL_PATH)
X_test = np.load(X_TEST_PATH)
y_test = np.load(Y_TEST_PATH)
label_classes = np.load(LABELS_PATH)

# -------------------------
# Streamlit App Config
# -------------------------
st.set_page_config(page_title="EEGNet Command Classifier", layout="wide")
st.title("🧠 WissAI EEG Command Classification Demo")
st.markdown("This app demonstrates EEG command classification using the trained **CNN-LSTM** model on 4 classes: `yes`, `no`, `stop`, `go`.")

# -------------------------
# Run Predictions
# -------------------------
y_pred_probs = model.predict(X_test)
y_pred = np.argmax(y_pred_probs, axis=1)
y_true = np.argmax(y_test, axis=1)

# -------------------------
# Confusion Matrix
# -------------------------
st.subheader("📊 Confusion Matrix")
cm = confusion_matrix(y_true, y_pred)
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=label_classes,
            yticklabels=label_classes,
            ax=ax)
plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix on Real Test Data")
st.pyplot(fig)

# -------------------------
# Classification Report
# -------------------------
st.subheader("📋 Classification Report")
report = classification_report(y_true, y_pred, target_names=label_classes, output_dict=True)
report_df = pd.DataFrame(report).transpose()
st.dataframe(report_df.style.format(precision=2))

# -------------------------
# Raw Prediction Probabilities
# -------------------------
st.subheader("📈 Example Predictions")
num_samples = min(5, len(X_test))
for i in range(num_samples):
    st.write(f"**Sample {i+1}** — True Label: `{label_classes[y_true[i]]}`")
    probs = y_pred_probs[i]
    prob_series = pd.Series(probs, index=label_classes)
    st.bar_chart(prob_series)
    st.markdown("---")

# -------------------------
# (Future) Upload CSV Section
# -------------------------
st.sidebar.header("📥 Upload New EEG Data (Coming Soon)")
st.sidebar.info("This demo currently uses saved EEG data. CSV upload functionality will be added in the next update.")
