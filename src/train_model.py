import csv
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline


from src.decision_rules import RISK_REVIEW_THRESHOLD


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = PROJECT_ROOT / "data" / "returns.csv"
MODEL_FILE = PROJECT_ROOT / "models" / "risk_model.joblib"

FEATURES = [
    "account_age_days",
    "total_orders",
    "return_ratio",
    "item_category",
    "delivery_to_return_days",
    "claim_amount",
    "return_reason",
]

NUMERIC_FEATURES = {
    "account_age_days",
    "total_orders",
    "return_ratio",
    "delivery_to_return_days",
    "claim_amount",
}


# Assumed business cost: missing one abusive claim is as bad as
# sending five genuine customers to manual review.
MISSED_ABUSE_COST = 5
FALSE_FLAG_COST = 1


def load_training_data():
    with CSV_FILE.open("r", newline="", encoding="utf-8") as csv_file:
        rows = list(csv.DictReader(csv_file))

    feature_rows = [
        {
            name: float(row[name]) if name in NUMERIC_FEATURES else row[name]
            for name in FEATURES
        }
        for row in rows
    ]
    labels = [int(row["is_abuse"]) for row in rows]
    customers = [row["customer_id"] for row in rows]

    return feature_rows, labels, customers


def split_by_customer(indices, customers, test_size):
    """Split so that no customer appears on both sides."""
    splitter = GroupShuffleSplit(
        n_splits=1, test_size=test_size, random_state=42
    )
    keep, held = next(splitter.split(
        indices, groups=[customers[i] for i in indices]
    ))
    return [indices[i] for i in keep], [indices[i] for i in held]


def evaluate(labels, scores, threshold):
    predicted = [int(score >= threshold) for score in scores]
    tn, fp, fn, tp = confusion_matrix(labels, predicted).ravel()
    return {
        "threshold": threshold,
        "precision": precision_score(labels, predicted, zero_division=0),
        "recall": recall_score(labels, predicted, zero_division=0),
        "missed_abuse": int(fn),
        "genuine_flagged": int(fp),
        "cost": int(fn * MISSED_ABUSE_COST + fp * FALSE_FLAG_COST),
    }


def train_model():
    feature_rows, labels, customers = load_training_data()

    rest, test = split_by_customer(
        list(range(len(labels))), customers, 0.2
    )
    train, validation = split_by_customer(rest, customers, 0.25)

    model = make_pipeline(
        DictVectorizer(),
        RandomForestClassifier(
            n_estimators=200,
            min_samples_leaf=10,
            class_weight="balanced",
            random_state=42,
        ),
    )
    model.fit(
        [feature_rows[i] for i in train], [labels[i] for i in train]
    )

    def score(indices):
        return model.predict_proba([feature_rows[i] for i in indices])[:, 1]

    print("Rows (train/validation/test):",
          len(train), len(validation), len(test))

    print("Validation threshold comparison:")
    validation_labels = [labels[i] for i in validation]
    validation_scores = score(validation)
    for step in range(4, 15):
        print(evaluate(validation_labels, validation_scores, step / 20))

    test_labels = [labels[i] for i in test]
    test_scores = score(test)
    print("Test ROC AUC:", round(roc_auc_score(test_labels, test_scores), 3))
    print("Test average precision:",
          round(average_precision_score(test_labels, test_scores), 3))
    print("Test abuse cases:", sum(test_labels))
    print("Test result:",
          evaluate(test_labels, test_scores, RISK_REVIEW_THRESHOLD))

    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "features": FEATURES,
            "threshold": RISK_REVIEW_THRESHOLD,
        },
        MODEL_FILE,
    )

    print(f"Saved trained model to {MODEL_FILE}")


if __name__ == "__main__":
    train_model()
