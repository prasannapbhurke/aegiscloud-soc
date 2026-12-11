"""
Machine Learning Anomaly Detection Engine using Isolation Forest.
Detects zero-day anomalies and behavioral outliers in cloud telemetry.
"""
import numpy as np
from datetime import datetime, timezone
from sklearn.ensemble import IsolationForest
from typing import Dict, Any, Tuple

class MLAnomalyDetector:
    def __init__(self, contamination: float = 0.05):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42
        )
        self.is_trained = False
        self._train_baseline_model()

    def _extract_features(self, log_dict: Dict[str, Any]) -> np.ndarray:
        """
        Extract numerical behavioral features from a log entry:
        - Hour of day (0-23)
        - Day of week (0-6)
        - Payload length
        - Status failure flag (0 or 1)
        - Status code (normalized)
        - Admin user flag (0 or 1)
        - High privilege action flag (0 or 1)
        - Geolocation distance proxy
        """
        ts = log_dict.get("timestamp") or datetime.now(timezone.utc)
        hour = ts.hour if hasattr(ts, "hour") else 12
        dow = ts.weekday() if hasattr(ts, "weekday") else 2

        payload = str(log_dict.get("payload_snippet", "") or "")
        uri = str(log_dict.get("request_uri", "") or "")
        payload_len = min(len(payload) + len(uri), 1000)

        status = str(log_dict.get("status", "")).upper()
        is_failure = 1.0 if status in ("FAILURE", "FAILED", "401", "403", "500") else 0.0

        status_code = float(log_dict.get("status_code") or (500 if is_failure else 200))

        user = str(log_dict.get("user_identity", "")).lower()
        is_admin = 1.0 if any(k in user for k in ("admin", "root", "system", "superuser")) else 0.0

        action = str(log_dict.get("action", "")).lower()
        high_priv = 1.0 if any(k in action for k in ("stop", "delete", "create", "put", "attach", "sudo", "exec")) else 0.0

        country = str(log_dict.get("source_country", "")).lower()
        is_domestic = 1.0 if country in ("united states", "us", "canada", "united kingdom") else 0.0

        return np.array([
            hour / 24.0,
            dow / 7.0,
            payload_len / 500.0,
            is_failure,
            (status_code - 200.0) / 300.0,
            is_admin,
            high_priv,
            1.0 - is_domestic
        ], dtype=np.float32)

    def _train_baseline_model(self):
        """Train Isolation Forest with synthetic baseline benign cloud enterprise telemetry."""
        np.random.seed(42)
        n_samples = 400

        # Normal activity features:
        # Typical working hours (9am - 6pm), low payload size, success status codes (200), domestic traffic
        hours = np.random.normal(13, 3, n_samples) % 24 / 24.0
        dow = np.random.randint(0, 5, n_samples) / 7.0
        payload_lens = np.random.exponential(30, n_samples) / 500.0
        failures = np.random.choice([0.0, 1.0], size=n_samples, p=[0.96, 0.04])
        status_codes = np.where(failures == 1.0, 0.67, 0.0) # 400 vs 200 normalized
        admin_flags = np.random.choice([0.0, 1.0], size=n_samples, p=[0.85, 0.15])
        high_privs = np.random.choice([0.0, 1.0], size=n_samples, p=[0.80, 0.20])
        foreign_flags = np.random.choice([0.0, 1.0], size=n_samples, p=[0.90, 0.10])

        X_train = np.column_stack([
            hours,
            dow,
            payload_lens,
            failures,
            status_codes,
            admin_flags,
            high_privs,
            foreign_flags
        ])

        self.model.fit(X_train)
        self.is_trained = True

    def score_event(self, log_dict: Dict[str, Any]) -> Tuple[bool, float]:
        """
        Analyze a log entry.
        Returns:
            (is_anomaly: bool, anomaly_score: float) where anomaly_score is in [0.0, 1.0]
        """
        if not self.is_trained:
            return False, 0.0

        features = self._extract_features(log_dict).reshape(1, -1)
        # Isolation Forest decision_function: higher = normal, lower = abnormal
        raw_score = self.model.decision_function(features)[0]
        prediction = self.model.predict(features)[0] # -1 = anomaly, 1 = normal

        # Map raw decision function to normalized anomaly probability [0.0, 1.0]
        # raw_score typically ranges from -0.3 (very anomalous) to +0.2 (very normal)
        normalized_score = float(1.0 / (1.0 + np.exp(raw_score * 10.0)))
        is_anomaly = bool(prediction == -1 or normalized_score > 0.70)

        return is_anomaly, round(normalized_score, 4)
