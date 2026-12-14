from django.apps import AppConfig


class DealershipConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "dealership"  # Apne app folder ka naam rakhein

    def ready(self):
        from .signals import connect_bill_signal
        connect_bill_signal(self.label)