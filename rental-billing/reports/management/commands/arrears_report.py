from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.core.management.base import BaseCommand

from properties.models import Lease


class Command(BaseCommand):
    help = "List tenants in arrears as of a date (YYYY-MM-DD), largest first"

    def add_arguments(self, parser):
        parser.add_argument("as_of")

    def handle(self, *args, **options):
        as_of = date.fromisoformat(options["as_of"])
        rows = []
        for lease in Lease.objects.all():
            # same rent rules as the tenant statement
            end = lease.end_date if lease.end_date and lease.end_date < as_of else as_of
            months = (end.year - lease.start_date.year) * 12 + (end.month - lease.start_date.month) + 1
            if months < 0:
                months = 0
            due = lease.monthly_rent * months

            received = sum(
                (p.amount for p in lease.payments.all() if p.paid_on <= as_of), Decimal("0")
            )

            owed = due - received
            fee = Decimal("0")
            if owed > 0 and as_of.day > 5:
                fee = (owed * Decimal("0.05")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            if owed > 0:
                rows.append((owed + fee, lease, owed, fee))

        rows.sort(key=lambda r: r[0], reverse=True)
        total = sum((r[0] for r in rows), Decimal("0"))
        self.stdout.write(f"{len(rows)} tenants in arrears, total owed {total}")
        for total_owed, lease, owed, fee in rows:
            self.stdout.write(f"  {lease.unit:<6} {lease.tenant:<18} balance={owed:>10} late_fee={fee:>8} owed={total_owed:>10}")
