"""
Automated data profiling tests.
Author: Rukiye Erdogan
"""

import pandas as pd
import pytest

from src.data_profiling import (
    DATA_PATH,
    load_dataset,
    profile_dataset,
    calculate_checksum,
)


@pytest.fixture(scope="module")
def dataset():
    return load_dataset(DATA_PATH)


def test_source_file_integrity():
    expected = (
        "30c6be3abd8dcfd3e6096c828bad8c2f"
        "011238620f5369220bd60cfc82700933"
    )

    assert calculate_checksum(DATA_PATH) == expected


def test_dataset_dimensions(dataset):
    assert dataset.shape == (30000, 25)


def test_customer_ids_unique(dataset):
    assert dataset["ID"].is_unique
    assert dataset["ID"].notna().all()


def test_no_missing_values(dataset):
    assert dataset.isna().sum().sum() == 0


def test_no_duplicate_records(dataset):
    assert dataset.duplicated().sum() == 0


def test_valid_default_labels(dataset):
    assert set(
        dataset["default payment next month"].unique()
    ) == {0, 1}


def test_payment_amounts_non_negative(dataset):
    columns = [
        f"PAY_AMT{i}" for i in range(1, 7)
    ]
    assert (dataset[columns] >= 0).all().all()


def test_duplicate_detection(dataset):
    sample = dataset.head(10).copy()

    modified = pd.concat(
        [sample, sample.iloc[[0]]],
        ignore_index=True
    )

    report = profile_dataset(modified)

    assert report["duplicate_records"] == 1
    assert report["duplicate_customer_ids"] == 1


def test_missing_value_detection(dataset):
    modified = dataset.head(10).copy()

    modified["BILL_AMT1"] = (
        modified["BILL_AMT1"].astype("Int64")
    )

    modified.loc[modified.index[0], "BILL_AMT1"] = pd.NA

    report = profile_dataset(modified)

    assert report["missing_values"] == 1
    assert (
        report["missing_values_by_column"]["BILL_AMT1"]
        == 1
    )


def test_negative_bill_detection(dataset):
    modified = dataset.head(1).copy()
    modified.loc[modified.index[0], "BILL_AMT1"] = -500

    report = profile_dataset(modified)

    assert report["negative_bill_amounts"]["BILL_AMT1"] == 1
