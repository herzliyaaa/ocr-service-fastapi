import re

from app.utils.helpers import (
    extract_installment,
    extract_price,
    fix_broken_prices,
    is_date,
)


INSTALLMENT_RE = re.compile(r"\d+\s*/\s*\d+")
DATE_RE = re.compile(r"\d{2} \w{3} \d{4}")
RANGE_RE = re.compile(r"\d{2} \w{3}\s*-\s*\d{2} \w{3}")


def parse_rows(rows):
    data = {
        "billName": None,
        "billAmount": None,
        "dueDate": None,
        "transactionRange": None,
        "categories": {
            "BNPL": [],
            "Installment": [],
        },
    }

    section = None
    item = None

    def flush():
        nonlocal item
        if item and section:
            data["categories"][section].append(item)
        item = None

    for row in rows:
        line = " ".join(i["text"] for i in row["items"])
        line = fix_broken_prices(line)

        if "Bill Details" in line:
            data["billName"] = line
            continue

        if line.startswith("Due Date"):
            data["dueDate"] = line
            continue

        if RANGE_RE.search(line):
            data["transactionRange"] = RANGE_RE.search(line).group()
            continue

        if "Bill Amount" in line:
            price = extract_price(line)
            if price:
                data["billAmount"] = price
            continue

        if "BNPL" in line:
            flush()
            section = "BNPL"
            continue

        if "Installment" in line:
            flush()
            section = "Installment"
            continue

        if section is None:
            continue

        if section == "BNPL":
            price = extract_price(line)

            if price:
                parts = line.split(price)
                name = parts[0].strip() if parts else line
                name = re.sub(r"\b\d+\.\d+\b", "", name).strip()

                data["categories"]["BNPL"].append({"name": name, "price": price})
                continue

            if DATE_RE.search(line):
                continue

            if item is None:
                item = {"name": line, "price": None}
            else:
                if is_date(line):
                    continue
                item["name"] += " " + line

        elif section == "Installment":
            price = extract_price(line)
            installment = extract_installment(line)

            if price and installment:
                name = line.replace(price, "").replace(installment, "").strip()
                name = re.sub(r"\b\d+\.\d+\b", "", name).strip()

                data["categories"]["Installment"].append(
                    {
                        "name": name,
                        "price": price,
                        "installment": installment,
                    }
                )
                continue

            if installment and not price:
                if item:
                    item["installment"] = installment
                continue

            if price and not installment:
                parts = line.split(price)
                name = parts[0].strip() if parts else line

                if item is None:
                    item = {
                        "name": name,
                        "price": price,
                        "installment": None,
                    }
                else:
                    item["price"] = price

                continue

            if item is None:
                item = {"name": line, "price": None, "installment": None}
            else:
                if is_date(line):
                    continue
                item["name"] += " " + line

    flush()
    return data