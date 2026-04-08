from django.contrib import admin
from .models import Customer, ResetPassword, EmailVerify,Address

# Register your models here.

admin.site.register(Customer)
admin.site.register(ResetPassword)
admin.site.register(EmailVerify)
admin.site.register(Address)

