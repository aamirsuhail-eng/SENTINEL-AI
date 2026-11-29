import joblib
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = ENGINE_DIR.parent
MODEL_PATH = ENGINE_DIR / "scam_model.joblib"
DEFAULT_DATASET = PROJECT_DIR / "data" / "expanded_messages.csv"
_model = None

def train_model(dataset_path=DEFAULT_DATASET):
    global _model
    dataset_path = Path(dataset_path)
    if not dataset_path.is_absolute():
        dataset_path = PROJECT_DIR / dataset_path
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    data = pd.read_csv(dataset_path).dropna(subset=["message", "label"])
    if not {"message", "label"}.issubset(data.columns):
        raise ValueError("Dataset must contain message and label columns.")
    X = data["message"].astype(str)
    y = data["label"].astype(str).str.strip().str.lower()
    if y.nunique() < 2 or y.value_counts().min() < 2:
        raise ValueError("Training data must contain at least two examples per class.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    model = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2))),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    model.fit(X_train, y_train)
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    joblib.dump(model, MODEL_PATH)
    _model = model
    return model

def load_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Model file missing. Run: python train_model.py")
        _model = joblib.load(MODEL_PATH)
    return _model

def predict_message(message):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Please enter a valid message.")
    model = load_model()
    prediction = model.predict([message])[0]
    probabilities = model.predict_proba([message])[0]
    return {
        "prediction": str(prediction),
        "confidence": round(float(max(probabilities)) * 100, 2)
    }
