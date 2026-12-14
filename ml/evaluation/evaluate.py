from sklearn.metrics import precision_recall_fscore_support, confusion_matrix, accuracy_score

def evaluate(clf, X, y):
    pred = clf.predict(X)
    labels = list(clf.classes_)
    p, r, f, _ = precision_recall_fscore_support(y, pred, labels=labels, zero_division=0)
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "per_class": {labels[i]: {"precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i])} for i in range(len(labels))},
        "confusion_matrix": confusion_matrix(y, pred, labels=labels).tolist(),
        "labels": labels,
    }
