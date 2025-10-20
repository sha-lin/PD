# dashboard/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Job, Quote

@receiver(post_save, sender=Job)
def create_initial_quote_for_job(sender, instance, created, **kwargs):
    if created:
        # only create initial quote if none exist
        if not instance.quotes.exists():
            from django.contrib.auth.models import User
            admin_user = User.objects.filter(is_superuser=True).first()
            version = 1
            base_cost = (instance.product.base_price * instance.quantity) if instance.product else 0
            est_vendor = instance.estimated_vendor_price or base_cost
            selling_price = est_vendor * 1.30  # default markup
            q = Quote.objects.create(
                job=instance,
                version=version,
                base_cost=base_cost,
                estimated_vendor_price=est_vendor,
                selling_price=selling_price,
                notes='Auto-generated initial quote on job creation',
                created_by=admin_user,
                auto_created=True
            )
            if not instance.estimated_vendor_price:
                instance.estimated_vendor_price = est_vendor
                instance.save(update_fields=['estimated_vendor_price'])
