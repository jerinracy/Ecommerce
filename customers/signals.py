from django.dispatch import receiver
from allauth.account.signals import user_signed_up
from .models import Customer


@receiver(user_signed_up)
def create_customer_on_google_login(request, sociallogin, **kwargs):
    user = sociallogin.user

    customer, created = Customer.objects.get_or_create(
        user=user,
        defaults={"verification_status": True}
    )

    # If customer existed but wasn't verified, verify now
    if not created and not customer.verification_status:
        customer.verification_status = True
        customer.save()
