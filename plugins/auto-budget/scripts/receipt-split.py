"""Calculate receipt category totals and a roommate transfer from JSON on stdin."""

import json
import sys


def integer(value, field):
    if type(value) is not int:
        raise ValueError(f"{field} must be an integer")
    return value


def item_indexes(indexes, item_count):
    if not isinstance(indexes, list) or not indexes:
        raise ValueError("an allocation needs at least one item index")
    for index in indexes:
        if not 0 <= integer(index, "item index") < item_count:
            raise ValueError("item index is outside the receipt")
    if len(set(indexes)) != len(indexes):
        raise ValueError("an allocation repeats an item index")
    return sorted(indexes)


def prorate(cents, weights):
    """Distribute whole cents by weight, giving residual cents in input order."""
    if cents == 0:
        return [0] * len(weights)

    total = sum(weights)
    if total == 0:
        raise ValueError("a nonzero allocation needs a positive total weight")

    portions = [divmod(abs(cents) * weight, total) for weight in weights]
    amounts = [whole for whole, _ in portions]
    residual = abs(cents) - sum(amounts)
    for index, (_, remainder) in enumerate(portions):
        if not residual:
            break
        if remainder:
            amounts[index] += 1
            residual -= 1
    return [-amount for amount in amounts] if cents < 0 else amounts


def split_receipt(receipt):
    posted = integer(receipt["posted_cents"], "posted_cents")
    categories = []
    amounts = []
    for item in receipt["items"]:
        category = item["category"]
        amount = integer(item["cents"], "item cents")
        if not isinstance(category, str) or not category.strip() or amount < 0:
            raise ValueError("items need a category and nonnegative cents")
        categories.append(category)
        amounts.append(amount)
    if not amounts:
        raise ValueError("the receipt needs at least one item")

    for adjustment in receipt.get("adjustments", []):
        indexes = item_indexes(adjustment["items"], len(amounts))
        cents = integer(adjustment["cents"], "adjustment cents")
        shares = prorate(cents, [amounts[index] for index in indexes])
        for index, share in zip(indexes, shares):
            amounts[index] += share
            if amounts[index] < 0:
                raise ValueError("a discount exceeds an item's amount")
    if sum(amounts) != abs(posted):
        raise ValueError(f"item total is {sum(amounts)} cents, expected {abs(posted)}")

    category_totals = {}
    for category, amount in zip(categories, amounts):
        category_totals[category] = category_totals.get(category, 0) + amount

    roommate_total = 0
    assigned = set()
    for group in receipt.get("roommate_groups", []):
        indexes = item_indexes(group["items"], len(amounts))
        if assigned.intersection(indexes):
            raise ValueError("an item belongs to multiple roommate groups")
        assigned.update(indexes)
        numerator = integer(group["numerator"], "roommate numerator")
        denominator = integer(group["denominator"], "roommate denominator")
        if denominator <= 0 or not 0 <= numerator <= denominator:
            raise ValueError("the roommate fraction must be between zero and one")

        group_totals = {}
        for index in indexes:
            category = categories[index]
            group_totals[category] = group_totals.get(category, 0) + amounts[index]
        share, remainder = divmod(sum(group_totals.values()) * numerator, denominator)
        if remainder * 2 >= denominator:
            share += 1
        roommate_total += share
        for category, deduction in zip(group_totals, prorate(share, group_totals.values())):
            category_totals[category] -= deduction

    sign = -1 if posted < 0 else 1
    signed_categories = {
        category: sign * amount for category, amount in category_totals.items() if amount
    }
    signed_roommate = sign * roommate_total
    if sum(signed_categories.values()) + signed_roommate != posted:
        raise ValueError("the split does not add up to the posted amount")
    return {"category_cents": signed_categories, "roommate_cents": signed_roommate}


if __name__ == "__main__":
    try:
        result = split_receipt(json.load(sys.stdin))
    except (KeyError, TypeError, ValueError) as error:
        sys.exit(f"Cannot split receipt: {error}")
    print(json.dumps(result))
