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
    return dict(loan_amnt=15000.0, term=36, annual_inc=60000.0, dti=18.0, emp_length=5.0, credit_history_years=12.0,
                open_acc=10.0, pub_rec=0.0, revol_bal=12000.0, revol_util=55.0, total_acc=24.0, mort_acc=1.0,
                pub_rec_bankruptcies=0.0, home_ownership="MORTGAGE", purpose="debt_consolidation", application_type="INDIVIDUAL")
