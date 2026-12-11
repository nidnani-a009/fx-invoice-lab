"""Compare a fixed home-currency invoice with a hedged foreign invoice."""

import argparse
from decimal import Decimal, InvalidOperation, localcontext


def compare(amount, forward, fixed, forward_fee, fixed_fee, future_spot):
    """Rates are home currency per one unit of foreign currency."""
    with localcontext() as context:
        context.prec = 40
        hedged = amount * forward + forward_fee
        fixed_total = fixed + fixed_fee
        return {
            "hedged": hedged,
            "fixed": fixed_total,
            "unhedged": amount * future_spot + forward_fee if future_spot is not None else None,
            "fixed_less_hedged": fixed_total - hedged,
            "break_even_forward": (fixed_total - forward_fee) / amount,
        }


def decimal_argument(value):
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("enter a decimal number without commas") from exc
    if not number.is_finite() or number < 0:
        raise argparse.ArgumentTypeError("enter a finite, nonnegative number")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--foreign-amount", type=decimal_argument, required=True)
    parser.add_argument("--forward-rate", type=decimal_argument, required=True,
                        help="home currency per one unit of foreign currency")
    parser.add_argument("--fixed-invoice", type=decimal_argument, required=True,
                        help="fixed amount quoted in home currency before fees")
    parser.add_argument("--forward-fee", type=decimal_argument, default=Decimal(0),
                        help="fee in home currency, also used for the optional unhedged example")
    parser.add_argument("--fixed-fee", type=decimal_argument, default=Decimal(0),
                        help="fee in home currency")
    parser.add_argument("--future-spot", type=decimal_argument,
                        help="optional hypothetical future rate in the same direction as the forward")
    parser.add_argument("--home", default="INR", help="home currency label, default INR")
    args = parser.parse_args()
    if args.foreign_amount <= 0 or args.forward_rate <= 0 or args.fixed_invoice <= 0:
        parser.error("invoice amounts and exchange rates must be positive")
    if args.future_spot is not None and args.future_spot <= 0:
        parser.error("invoice amounts and exchange rates must be positive")
    result = compare(args.foreign_amount, args.forward_rate, args.fixed_invoice,
                     args.forward_fee, args.fixed_fee, args.future_spot)

    def money(key):
        return f"{args.home} {result[key]:,.2f}"

    print(f"Hedged foreign invoice: {money('hedged')}")
    print(f"Fixed home-currency invoice: {money('fixed')}")
    if result["unhedged"] is not None:
        print(f"Unhedged at scenario spot rate: {money('unhedged')}")
    print(f"Fixed minus hedged: {money('fixed_less_hedged')}")
    if result["break_even_forward"] > 0:
        print(f"Break-even forward: {result['break_even_forward']:.8f} {args.home} per foreign unit")
    else:
        print("No positive break-even forward rate at these fees.")


if __name__ == "__main__":
    main()
