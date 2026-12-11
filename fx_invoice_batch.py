"""Compare several invoice quotes from a CSV file and write results to standard output."""

import argparse
import csv
import sys

from fx_invoice import compare, decimal_argument

REQUIRED = ("foreign_amount", "forward_rate", "fixed_invoice")
OPTIONAL = ("forward_fee", "fixed_fee", "future_spot")
OUTPUT = ("hedged", "fixed", "unhedged", "fixed_less_hedged", "break_even_forward")


def results(source):
    reader = csv.DictReader(source, strict=True)
    columns = reader.fieldnames or []
    if len(columns) != len(set(columns)):
        raise ValueError("CSV column names must be unique")
    missing = [name for name in REQUIRED if name not in columns]
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    collisions = [name for name in OUTPUT if name in columns]
    if collisions:
        raise ValueError(f"reserved output column names: {', '.join(collisions)}")

    rows = []
    for row in reader:
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("the row has a different number of fields than the header")
            values = [decimal_argument(row[name].strip()) for name in REQUIRED]
            if any(value <= 0 for value in values):
                raise ValueError("invoice amounts and exchange rates must be positive")
            optional = [(row.get(name) or "").strip() for name in OPTIONAL]
            fees = [decimal_argument(value or "0") for value in optional[:2]]
            spot = decimal_argument(optional[2]) if optional[2] else None
            if spot is not None and spot <= 0:
                raise ValueError("the future spot rate must be positive")
        except (ValueError, argparse.ArgumentTypeError) as exc:
            raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
        result = compare(*values, *fees, spot)
        rows.append({**row, **{key: result[key] for key in OUTPUT}})
    return columns + list(OUTPUT), rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", help="CSV file containing comparable quotes")
    args = parser.parse_args()
    try:
        with open(args.input_csv, newline="", encoding="utf-8-sig") as source:
            headers, rows = results(source)
    except (OSError, UnicodeError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    writer = csv.DictWriter(sys.stdout, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
