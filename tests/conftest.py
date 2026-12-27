import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "app")]
import pytest
from kredi_risk.model import load_bundle


@pytest.fixture(scope="session")
def bundle():
    return load_bundle()


@pytest.fixture(scope="session")
def model(bundle):
    return bundle["models"][bundle["primary"]]


@pytest.fixture(scope="session")
def support(bundle):
    return bundle["meta"]["support"]


@pytest.fixture
def app():
    return dict(loan_amnt=8000.0, term=36, annual_inc=60000.0, age=30.0, emp_length=5.0, credit_history_years=6.0,
                home_ownership="MORTGAGE", purpose="PERSONAL", prior_default="N")
