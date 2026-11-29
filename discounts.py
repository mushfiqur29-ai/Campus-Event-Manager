"""PATTERN 2 - Strategy (behavioral).

Each discount rule is its own small class with the same method: calculate_fee().
The registration code can use any of them without caring which one it got.
To add a new rule: write a new class here and add one "if" to choose_discount().
"""

EARLY_BIRD_DAYS = 7  # register at least this many days ahead to get the early bird price


class DiscountStrategy:
    name = "No discount"

    def calculate_fee(self, base_fee):
        raise NotImplementedError("Child classes must write this method")


class NoDiscount(DiscountStrategy):
    name = "No discount"

    def calculate_fee(self, base_fee):
        return round(base_fee, 2)


class MemberDiscount(DiscountStrategy):
    name = "Club member discount (20%)"

    def calculate_fee(self, base_fee):
        return round(base_fee * 0.80, 2)


class EarlyBirdDiscount(DiscountStrategy):
    name = "Early bird discount (10%)"

    def calculate_fee(self, base_fee):
        return round(base_fee * 0.90, 2)


def choose_discount(is_member, days_until_event):
    """Pick one strategy. Discounts do not stack: members get 20%, otherwise early birds get 10%."""
    if is_member:
        return MemberDiscount()
    if days_until_event >= EARLY_BIRD_DAYS:
        return EarlyBirdDiscount()
    return NoDiscount()
