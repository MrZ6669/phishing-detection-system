"""
Evaluation metrics utilities for model performance auditing.
"""
from typing import Dict, Any
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)


class ModelEvaluator:
    """
    Standardized evaluator generating reproducibility metrics for model cards.
    """

    @staticmethod
    def evaluate_predictions(y_true, y_pred, y_proba=None) -> Dict[str, Any]:
        """
        Computes standard classification evaluation metrics.
        """
        acc = accuracy_score(y_true, y_pred)
        prec = precision_score(y_true, y_pred, zero_division=0)
        rec = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)

        metrics = {
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
        }

        if y_proba is not None:
            try:
                metrics["roc_auc"] = round(float(roc_auc_score(y_true, y_proba)), 4)
            except Exception:
                metrics["roc_auc"] = None

        cm = confusion_matrix(y_true, y_pred)
        metrics["confusion_matrix"] = cm.tolist()

        return metrics
