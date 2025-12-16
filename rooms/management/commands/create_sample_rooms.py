from django.core.management.base import BaseCommand

from rooms.models import Room


class Command(BaseCommand):
    help = "Create 5 sample rooms if they don't already exist"

    def handle(self, *args, **options):
        sample_rooms = [
            {"room_number": "101", "rent_amount": 8000, "deposit_amount": 20000},
            {"room_number": "102", "rent_amount": 8500, "deposit_amount": 22000},
            {"room_number": "201", "rent_amount": 9000, "deposit_amount": 25000},
            {"room_number": "202", "rent_amount": 9500, "deposit_amount": 27000},
            {"room_number": "301", "rent_amount": 10000, "deposit_amount": 30000},
        ]

        created_count = 0
        for data in sample_rooms:
            room, created = Room.objects.get_or_create(
                room_number=data["room_number"],
                defaults={
                    "rent_amount": data["rent_amount"],
                    "deposit_amount": data["deposit_amount"],
                    "is_available": True,
                },
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Sample rooms created: {created_count}, existing rooms skipped: {len(sample_rooms) - created_count}")
        )
