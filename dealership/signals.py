from decimal import Decimal
from django.apps import apps
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import (
    Notification,
    ServiceJob,
    create_customer_notification,
    service_apointment,
    servicejobitems,
)

BILL_MODEL_NAME = "ServiceBill"


def _calculate_job_total(job):
    total = Decimal("0.00")
    rows = servicejobitems.objects.filter(jobcard=job).select_related("item")
    for row in rows:
        base = (row.price or Decimal("0.00")) * (row.qty or Decimal("0.00"))
        gst_pct = Decimal(str(row.item.gstpercentage or 0)) if row.item else Decimal("0")
        total += base + (base * gst_pct / Decimal("100"))
    return total.quantize(Decimal("0.01"))


@receiver(post_save, sender=service_apointment)
def on_appointment_saved(sender, instance, created, **kwargs):
    customer = getattr(instance, "customer_id", None)
    if not customer:
        return

    status_val = (instance.status or "").strip().lower()
    if status_val not in {"scheduled", "confirmed", "approved"}:
        return

    veh_no = instance.vehicle_id.registration_number if instance.vehicle_id else ""
    date_str = instance.appointment_date.strftime("%d %b %Y") if instance.appointment_date else ""
    time_str = instance.appointment_time.strftime("%I:%M %p") if instance.appointment_time else ""

    if status_val == "scheduled":
        title = "Appointment Scheduled"
        message = (
            f"Aapki {instance.service_type} appointment ({veh_no}) "
            f"{date_str} ko {time_str} par scheduled ho gayi hai. "
            f"Service center pahunchne par status Confirmed ho jayega."
        ).strip()
    else:
        title = "Appointment Confirmed"
        message = (
            f"Aapki {instance.service_type} appointment ({veh_no}) "
            f"{date_str} ko {time_str} par confirm ho gayi hai."
        ).strip()

    Notification.objects.filter(
        customer=customer,
        notif_type="appointment",
        reference_id=instance.id,
    ).delete()

    create_customer_notification(
        customer=customer,
        title=title,
        message=message,
        notif_type="appointment",
        reference_id=instance.id,
    )


def _send_job_bill_notification(job):
    appt = getattr(job, "appointment_id", None)
    customer = getattr(appt, "customer_id", None) if appt else None
    if not customer or job.status != 3:
        return

    total = _calculate_job_total(job)
    Notification.objects.filter(
        customer=customer,
        notif_type="billing",
        reference_id=job.id,
    ).delete()

    create_customer_notification(
        customer=customer,
        title=f"New Bill Generated (#{job.job_card_number})",
        message=f"Aapka service bill ({job.job_card_number}) ₹{total} ke liye ban gaya hai. Tap karke bill dekhein.",
        notif_type="billing",
        reference_id=job.id,
    )


@receiver(post_save, sender=ServiceJob)
def on_service_job_saved(sender, instance, created, **kwargs):
    _send_job_bill_notification(instance)


@receiver(post_save, sender=servicejobitems)
def on_service_job_item_saved(sender, instance, created, **kwargs):
    if instance.jobcard:
        _send_job_bill_notification(instance.jobcard)


def _resolve_customer_from_bill(bill_obj):
    customer = getattr(bill_obj, "customer", None) or getattr(bill_obj, "customer_id", None)
    if customer is not None:
        return customer

    jobcard = getattr(bill_obj, "jobcard", None) or getattr(bill_obj, "jobcard_id", None)
    if jobcard is not None:
        appointment = getattr(jobcard, "appointment_id", None) or getattr(jobcard, "appointment", None)
        if appointment is not None:
            return getattr(appointment, "customer_id", None) or getattr(appointment, "customer", None)

    return None


def on_bill_saved(sender, instance, created, **kwargs):
    if not created:
        return

    customer = _resolve_customer_from_bill(instance)
    if customer is None:
        return

    bill_no = (
        getattr(instance, "bill_number", None)
        or getattr(instance, "invoice_number", None)
        or f"BILL-{instance.id}"
    )
    amount = (
        getattr(instance, "total_amount", None)
        or getattr(instance, "grand_total", None)
        or getattr(instance, "amount", None)
    )

    title = f"New Bill Generated ({bill_no})"
    if amount is not None:
        message = f"Aapka service bill ({bill_no}) ₹{amount} ke liye ban gaya hai. Tap karke bill dekhein."
    else:
        message = f"Aapka service bill ({bill_no}) ban gaya hai. Tap karke bill dekhein."

    create_customer_notification(
        customer=customer,
        title=title,
        message=message,
        notif_type="billing",
        reference_id=instance.id,
    )


def connect_bill_signal(app_label):
    try:
        BillModel = apps.get_model(app_label, BILL_MODEL_NAME)
    except LookupError:
        return
    if BillModel is not None:
        post_save.connect(on_bill_saved, sender=BillModel, dispatch_uid="notify_on_bill_created")