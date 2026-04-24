import pickle
from pathlib import Path
from typing import Any

import pandas as pd


class MLService:
    def __init__(self) -> None:
        self.model = None

    def load_model(self, model_path: str) -> None:
        path = Path(model_path)

        if not path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")

        with path.open("rb") as model_file:
            self.model = pickle.load(model_file)

    def predict_price(self, surface: float, ville: str, chambres: int) -> float:
        if self.model is None:
            raise ValueError("Model is not loaded. Call load_model() before predict_price().")

        features = pd.DataFrame(
            [
                {
                    "surface": surface,
                    "ville": ville,
                    "chambres": chambres,
                }
            ]
        )

        prediction = self.model.predict(features)
        return float(prediction[0])

    def predict(self, data: Any) -> float:
        return self.predict_price(
            surface=data.surface,
            ville=data.ville,
            chambres=data.chambres,
        )
