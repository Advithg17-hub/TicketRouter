import os
from pathlib import Path
import mlflow

def setup_mlflow():
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(tracking_uri)
    artifact_root = Path(os.getenv("MLFLOW_ARTIFACT_ROOT", "mlartifacts")).resolve()
    artifact_root.mkdir(parents=True, exist_ok=True)
    if mlflow.get_experiment_by_name("ticket-router") is None:
        mlflow.create_experiment("ticket-router", artifact_location=artifact_root.as_uri())
    mlflow.set_experiment("ticket-router")
