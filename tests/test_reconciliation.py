import pandas as pd
import pytest

from src.reconcile_credit_data import reconcile_frames


@pytest.fixture
def sample():
    return pd.DataFrame({
        "ID": [1, 2, 3],
        "BILL_AMT1": [1000, 2000, -500],
        "PAY_AMT1": [500, 1000, 0]
    })


def test_identical_records(sample):
    result = reconcile_frames(sample, sample.copy())
    assert result["status"] == "PASS"
    assert result["compared_values"] == 9


def test_missing_record_detection(sample):
    modified = sample.iloc[:-1].copy()

    with pytest.raises(ValueError, match="Record count"):
        reconcile_frames(sample, modified)


def test_duplicate_id_detection(sample):
    modified = sample.copy()
    modified.loc[1, "ID"] = 1

    with pytest.raises(ValueError, match="Duplicate target"):
        reconcile_frames(sample, modified)


def test_incorrect_financial_value_detection(sample):
    modified = sample.copy()
    modified.loc[0, "BILL_AMT1"] += 1

    with pytest.raises(ValueError, match="value mismatch"):
        reconcile_frames(sample, modified)


def test_record_order_independence(sample):
    modified = sample.iloc[::-1].copy()
    assert reconcile_frames(sample, modified)["status"] == "PASS"


def test_schema_mismatch_detection(sample):
    modified = sample.drop(columns=["PAY_AMT1"])

    with pytest.raises(ValueError, match="Schema mismatch"):
        reconcile_frames(sample, modified)
