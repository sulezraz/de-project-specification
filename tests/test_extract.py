import csv
import os
from extract import extract_data


def test_file_created():
    table_name = "currency"
    expected = True

    result = extract_data(table_name)

    assert os.path.isfile(result) == expected


def test_file_is_not_empty():
    table_name = "currency"
    expected = 0

    result = extract_data(table_name)

    assert os.stat(result).st_size > expected


def test_correct_file_name():
    table_name = "currency"
    expected = "currency.csv"

    result = extract_data(table_name)

    assert os.path.basename(result) == expected


def test_correct_headers():
    table_name = "currency"
    expected = ["currency_id", "currency_code",
                "created_at", "last_updated"]

    result = extract_data(table_name)

    with open(result, "r") as file:
        reader = csv.reader(file)
        headers = next(reader)

    assert headers == expected


def test_file_contains_records():
    table_name = "currency"
    expected = 0

    result = extract_data(table_name)

    with open(result, "r") as file:
        reader = csv.reader(file)
        next(reader)
        records = list(reader)

    assert len(records) > expected

