from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.core.management.base import BaseCommand

from properties.models import Lease


class Command(BaseCommand):
    help = "Print a statement for every lease as of a date (YYYY-MM-DD)"

    def add_arguments(self, parser):
        parser.add_argument("as_of")

    def handle(self, *args, **options):
        as_of = date.fromisoformat(options["as_of"])
        for lease in Lease.objects.order_by("unit"):
            # months of rent charged so far (start month counts, stop at end date)
            last = min(as_of, lease.end_date) if lease.end_date else as_of
            months = (last.year - lease.start_date.year) * 12 + last.month - lease.start_date.month + 1
            months = max(months, 0)
            rent_due = lease.monthly_rent * months

            # payments received up to the date
            paid = Decimal("0")
            for payment in lease.payments.all():
                if payment.paid_on <= as_of:
                    paid += payment.amount

            # 5% late fee on any balance still owed after the 5th of the month
            balance = rent_due - paid
            late_fee = Decimal("0")
            if balance > 0 and as_of.day > 5:
                late_fee = (balance * Decimal("0.05")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            self.stdout.write(
                f"{lease.unit:<6} {lease.tenant:<18} due={rent_due:>10} paid={paid:>10} "
                f"balance={balance:>10} late_fee={late_fee:>8} owed={balance + late_fee:>10}"
            )
