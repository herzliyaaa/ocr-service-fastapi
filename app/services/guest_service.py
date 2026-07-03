from collections import defaultdict

from app.services.scan_service import _parse_money
from app.services.transaction_service import list_transactions_by_assignee


def get_guest_summary(guest_name: str):
    transactions = list_transactions_by_assignee(guest_name)
    bills = defaultdict(list)

    for transaction in transactions:
        bill_name = transaction.get("billName") or "Unassigned Bill"
        bills[bill_name].append(transaction)

    bill_summaries = []
    total_amount = 0.0

    for bill_name, bill_transactions in bills.items():
        transaction_total = sum(_parse_money(item.get("amount")) for item in bill_transactions)
        bill_amount = _parse_money(bill_transactions[0].get("billAmount")) if bill_transactions else 0.0
        total_amount += transaction_total

        bill_summaries.append(
            {
                "bill_name": bill_name,
                "bill_amount": bill_amount,
                "transaction_total": transaction_total,
                "due_date": bill_transactions[0].get("dueDate") if bill_transactions else None,
                "transaction_range": bill_transactions[0].get("transactionRange") if bill_transactions else None,
                "transactions": bill_transactions,
            }
        )

    return {
        "guest_name": guest_name,
        "total_amount": total_amount,
        "bills": bill_summaries,
        "transactions": transactions,
    }