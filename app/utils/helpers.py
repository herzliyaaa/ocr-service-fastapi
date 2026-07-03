import re


PRICE_RE = re.compile(r"\+\s*P?\s*\d[\d,]*(?:\.\d{1,2})?")


def normalize_price(price):
    if not price:
        return None

    price = re.sub(r"\s+", "", price)

    if not price.startswith("+"):
        price = "+" + price

    if not price.startswith("+P"):
        price = price.replace("+", "+P", 1)

    return price


def clean(text: str) -> str:
    return text.replace(">", "").replace("[", "").replace("]", "").strip()


def y_center(box):
    return (box[1] + box[3]) / 2


def group_rows(boxes, texts, y_threshold=25):
    items = []

    for box, text in zip(boxes, texts):
        items.append(
            {
                "text": clean(text),
                "box": box,
                "x": box[0],
                "y": box[1],
                "yc": y_center(box),
            }
        )

    items.sort(key=lambda item: item["yc"])

    rows = []

    for item in items:
        placed = False

        for row in rows:
            if abs(row["yc"] - item["yc"]) < y_threshold:
                row["items"].append(item)
                row["yc"] = sum(i["yc"] for i in row["items"]) / len(row["items"])
                placed = True
                break

        if not placed:
            rows.append({"yc": item["yc"], "items": [item]})

    for row in rows:
        row["items"].sort(key=lambda item: item["x"])

    return rows


def is_price(text: str) -> bool:
    return bool(re.fullmatch(PRICE_RE, text.replace(" ", "")))


def is_date(text: str) -> bool:
    return bool(re.fullmatch(r"\d{2} \w{3} \d{4}", text))


def extract_price(text):
    match = PRICE_RE.search(text)
    if not match:
        return None
    return normalize_price(match.group())


def extract_installment(text: str):
    match = re.search(r"\d+\s*/\s*\d+", text)
    return match.group().replace(" ", "") if match else None


def fix_broken_prices(line):
    return re.sub(r"\+\s*P\s*(\d{1,3}),?$", "", line)