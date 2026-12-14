import os, joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from ml.preprocessing.features import FEATURES, CLASSES
from ml.evaluation.evaluate import evaluate

def train_model(X, y, output_path, n_estimators=100, random_state=42):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=random_state, stratify=y)
    clf = RandomForestClassifier(n_estimators=n_estimators, random_state=random_state, class_weight="balanced")
    clf.fit(Xtr, ytr)
    metrics = evaluate(clf, Xte, yte)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    joblib.dump({"model": clf, "features": FEATURES, "classes": CLASSES}, output_path)
    return clf, metrics
