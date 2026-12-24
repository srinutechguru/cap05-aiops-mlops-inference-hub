import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

def train_and_save(output_path: str = "model.pkl") -> None:
    rng = np.random.default_rng(42)
    # Synthetic features: [glucose, bmi, age, blood_pressure]
    X = rng.normal(loc=[120, 27, 40, 75], scale=[30, 5, 12, 12], size=(400, 4))
    y = ((X[:, 0] > 140) | ((X[:, 1] > 30) & (X[:, 2] > 45))).astype(int)

    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)
    joblib.dump(model, output_path)
    print(f"[OK] Saved trained RandomForestClassifier to {output_path}")

if __name__ == "__main__":
    train_and_save()
