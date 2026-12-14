import csv
import numpy as np
FEATURES = ["blue","green","red","nir","swir1","swir2","mndwi","ndvi","ndbi","bsi","mndwi_t1","ndvi_t1","ndbi_t1","mndwi_t2","ndvi_t2","ndbi_t2"]
CLASSES = ["water","builtup","vegetation","baresoil","other"]

def extract_features(bands: dict) -> list:
    return [float(bands.get(f, 0) or 0) for f in FEATURES]

def load_labeled_csv(path: str):
    X, y = [], []
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader([ln for ln in fh if not ln.lstrip().startswith("#")]):
            X.append([float(row.get(f) or 0) for f in FEATURES])
            y.append(row["label"])
    return np.array(X, dtype=float), np.array(y)

