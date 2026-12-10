import json

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from djangoapp.models import CarMake, CarModel


class Command(BaseCommand):
    help = "Import makes and models from the starter inventory."

    @transaction.atomic
    def handle(self, *args, **options):
        source = settings.BASE_DIR / "database" / "data" / "car_records.json"
        for record in json.loads(source.read_text())["cars"]:
            make, _ = CarMake.objects.get_or_create(name=record["make"])
            CarModel.objects.get_or_create(
                make=make, name=record["model"], year=record["year"],
                defaults={"body_type": record["bodyType"]},
            )
        self.stdout.write(f"Loaded {CarMake.objects.count()} makes and {CarModel.objects.count()} models.")
