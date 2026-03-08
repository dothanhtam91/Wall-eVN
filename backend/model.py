"""Train EEG clench classifier from Eeg_data.csv and save model + scaler."""
from pathlib import Path

import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# Paths (run from project root or backend/)
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_PATH = SCRIPT_DIR / "Eeg_data.csv"
MODEL_PATH = SCRIPT_DIR / "eeg_model.pkl"
SCALER_PATH = SCRIPT_DIR / "eeg_scaler.pkl"


def train():
    """Load data, train model, save artifacts."""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Eeg_data.csv not found at {DATA_PATH}")

    # 1. Load data
    df = pd.read_csv(DATA_PATH)

    # 2. Filter for Normal (0) and Clenching (1)
    target_labels = [0.0, 1.0]
    df_filtered = df[df["label"].isin(target_labels)].copy()

    X = df_filtered.drop("label", axis=1)
    y = df_filtered["label"]

    # 3. Split and Scale
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 4. Train Model
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train_scaled, y_train)

    # 5. Evaluate
    y_pred = rf_model.predict(X_test_scaled)
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print(classification_report(y_test, y_pred, target_names=["Normal", "Clenching"]))

    # 6. Save model and scaler
    joblib.dump(rf_model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved scaler to {SCALER_PATH}")


if __name__ == "__main__":
    train()
