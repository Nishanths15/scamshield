import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("models")
    os.environ["SCAMSHIELD_MODEL_DIR"] = str(d)
    from scamshield.train import train

    train(n=12_000, model_dir=d)
    return d


@pytest.fixture(scope="session")
def engine(model_dir):
    from scamshield.engine import ScamShield

    return ScamShield(model_dir)
