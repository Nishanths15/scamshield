"""Central configuration. Paths can be overridden with environment variables."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("SCAMSHIELD_DATA_DIR", ROOT / "data"))
MODEL_DIR = Path(os.environ.get("SCAMSHIELD_MODEL_DIR", ROOT / "models"))
WEB_DIR = ROOT / "web"

# Features fed to the LightGBM risk model (order matters; saved with the model).
NUMERIC_FEATURES = [
    "is_collect",
    "amount",
    "log_amount",
    "amount_ratio",
    "payee_is_new",
    "payee_age_days",
    "hour",
    "night",
    "velocity_1h",
    "device_changed",
    "text_score",
]

# Cost-sensitive thresholding: a missed scam is far more costly than a false alarm.
COST_FALSE_NEGATIVE = 50.0
COST_FALSE_POSITIVE = 1.0

# Risk levels. The "warn" threshold is tuned on validation data during training;
# these two are fixed policy choices.
HIGH_RISK_THRESHOLD = 0.70   # delay and ask for confirmation
BLOCK_THRESHOLD = 0.90       # block outright (user can still contact their bank)

LANGUAGES = ("en", "ta", "hi")
RANDOM_SEED = 42
