import os, json, joblib, csv
import numpy as np
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.ml_model import MLModel
from app.schemas.ml import ModelStatus, TrainResponse
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix

FEATURES = ["blue","green","red","nir","swir1","swir2","mndwi","ndvi","ndbi","bsi","mndwi_t1","ndvi_t1","ndbi_t1","mndwi_t2","ndvi_t2","ndbi_t2"]
CLASS_LABELS = ["water","builtup","vegetation","baresoil","other"]

def _model_path(version: str) -> str:
    os.makedirs(settings.ML_MODELS_DIR, exist_ok=True)
    return os.path.join(settings.ML_MODELS_DIR, f"rf_{version}.joblib")

def _load_csv(path: str):
    X, y = [], []
    with open(path, newline="", encoding="utf-8") as f:
        lines = [line for line in f if not line.lstrip().startswith("#")]
        reader = csv.DictReader(lines)
        for row in reader:
            try:
                X.append([float(row.get(k) or 0) for k in FEATURES])
            except (TypeError, ValueError):
                continue
            y.append(row["label"])
    return np.array(X, dtype=float), np.array(y)

def status(db: Session) -> ModelStatus:
    m = db.query(MLModel).order_by(MLModel.created_at.desc()).first()
    st = m.status if m else "untrained"
    trained = st == "trained"
    if st == "experimental":
        msg = "Experimental model trained on clearly-labeled example data only - not valid operational model"
    elif trained:
        msg = "Trained and evaluated model available"
    else:
        msg = "No trained model available. Supply a labeled dataset and run training."
    return ModelStatus(trained=trained, version=(m.version if m else None), status=st, message=msg)

def train(db: Session, model_version: str | None = None, data_path: str | None = None, use_example: bool = False) -> TrainResponse:
    version = model_version or settings.ML_DEFAULT_MODEL_VERSION
    backend_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    repo_root = os.path.dirname(backend_root)
    example_path = os.path.join(backend_root, "ml", "data", "example_training_samples.csv")
    if not os.path.exists(example_path):
        example_path = os.path.join(repo_root, "ml", "data", "example_training_samples.csv")
    path = data_path or (example_path if use_example else os.environ.get("ML_TRAINING_DATA"))
    if not path or not os.path.exists(path):
        return TrainResponse(status="no_labeled_data", model_version=version, message="No labeled training dataset found. Provide a CSV with feature columns and a 'label' column.")
    X, y = _load_csv(path)
    if len(X) < len(CLASS_LABELS) * 2:
        return TrainResponse(status="insufficient_data", model_version=version, message="Not enough labeled samples.")
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    clf = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    clf.fit(Xtr, ytr)
    pred = clf.predict(Xte)
    labels = list(dict.fromkeys(list(y) + CLASS_LABELS))
    p, r, f, _ = precision_recall_fscore_support(yte, pred, labels=labels, zero_division=0)
    metrics = {"per_class": {labels[i]: {"precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i])} for i in range(len(labels))}, "confusion_matrix": confusion_matrix(yte, pred, labels=labels).tolist(), "labels": labels}
    out_path = _model_path(version)
    joblib.dump({"model": clf, "features": FEATURES, "version": version}, out_path)
    st = "experimental" if use_example else "trained"
    m = MLModel(name="random_forest", version=version, model_type="random_forest", file_path=out_path, status=st, metrics_json=metrics, feature_list_json=FEATURES, training_samples=len(Xtr))
    db.add(m); db.commit()
    return TrainResponse(status=st, model_version=version, metrics=metrics)

def predict(payload: dict) -> dict:
    version = payload.get("model_version") or settings.ML_DEFAULT_MODEL_VERSION
    path = _model_path(version)
    if not os.path.exists(path):
        return {"predictions": [], "model_version": version, "note": "Model not trained - no artifact available"}
    data = joblib.load(path)
    clf = data["model"]; feats = data["features"]
    out = []
    for s in payload.get("samples", []):
        vec = [float(s.get(f, 0) or 0) for f in feats]
        probs = clf.predict_proba([vec])[0]
        cls = clf.classes_[int(probs.argmax())]
        out.append({"class": cls, "confidence": float(probs.max())})
    return {"predictions": out, "model_version": version}
