import joblib

def load_model(path):
    return joblib.load(path)

def predict(model_bundle, samples):
    clf = model_bundle["model"]
    feats = model_bundle["features"]
    out = []
    for s in samples:
        vec = [float(s.get(f, 0) or 0) for f in feats]
        probs = clf.predict_proba([vec])[0]
        cls = clf.classes_[int(probs.argmax())]
        out.append({"class": str(cls), "confidence": float(probs.max())})
    return out
