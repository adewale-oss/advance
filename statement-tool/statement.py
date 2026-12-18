"""Categorise a bank statement export and print a monthly spending report.

Usage: python statement.py transactions.csv [--month 2026-11]
"""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal

CATEGORY_RULES = {
    "Food": ["shoprite", "spar", "chicken republic", "kilimanjaro", "dominos", "market"],
    "Transport": ["uber", "bolt", "fuel", "total energies", "brt", "lagride"],
    "Bills": ["ikeja electric", "dstv", "mtn", "airtel", "glo", "lawma", "water"],
    "Rent": ["rent", "landlord"],
    "Transfers": ["transfer to", "trf to"],
    "Income": ["salary", "transfer from", "refund"],
}


def main():
    parser = argparse.ArgumentParser(description="Monthly spending report")
    parser.add_argument("path")
    parser.add_argument("--month", help="only this month, YYYY-MM")
    args = parser.parse_args()

    # read and clean the CSV export
    rows = []
    with open(args.path, newline="", encoding="utf-8") as f:
        for raw in csv.DictReader(f):
            amount_text = raw["amount"].replace(",", "").replace("NGN", "").strip()
            if amount_text.startswith("(") and amount_text.endswith(")"):
                amount_text = "-" + amount_text[1:-1]
            rows.append(
                {
                    "date": raw["date"].strip(),
                    "description": raw["description"].strip(),
                    "amount": Decimal(amount_text),
                }
            )

    if args.month:
        rows = [r for r in rows if r["date"].startswith(args.month)]

    # decide a category for every transaction from keywords in the description
    for r in rows:
        text = r["description"].lower()
        r["category"] = "Other"
        for category, keywords in CATEGORY_RULES.items():
            if any(k in text for k in keywords):
                r["category"] = category
                break

    # totals per month and category
    totals = defaultdict(lambda: defaultdict(Decimal))
    for r in rows:
        totals[r["date"][:7]][r["category"]] += r["amount"]

    # print the report
    for month in sorted(totals):
        print(f"== {month} ==")
        spent = Decimal("0")
        for category, amount in sorted(totals[month].items(), key=lambda kv: kv[1]):
            sign = "-" if amount < 0 else " "
            whole, _, kobo = f"{abs(amount):.2f}".partition(".")
            groups = []
            while len(whole) > 3:
                groups.insert(0, whole[-3:])
                whole = whole[:-3]
            groups.insert(0, whole)
            print(f"  {category:<10} {sign}NGN {','.join(groups)}.{kobo:>2}")
            if amount < 0:
                spent += amount
        whole, _, kobo = f"{abs(spent):.2f}".partition(".")
        groups = []
        while len(whole) > 3:
            groups.insert(0, whole[-3:])
            whole = whole[:-3]
        groups.insert(0, whole)
        print(f"  {'Spent':<10} -NGN {','.join(groups)}.{kobo}")


if __name__ == "__main__":
    main()
