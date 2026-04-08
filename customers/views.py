from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.views import View
from django.core.mail import send_mail
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
import requests
from django.conf import settings
import uuid
from django.db import transaction
from sslcommerz_lib import SSLCOMMERZ
from django.db.models import Sum


from .models import Customer, ResetPassword, EmailVerify, Address 
from products.models import Cart
from orders.models import Order, OrderItem


# Create your views here.


class RegisterView(View):

    def get(self, request):
        return render(request, "auth/signup.html")

    def post(self, request):
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password1")
        confirm_password = request.POST.get("password2")

        if not all([first_name, last_name, email, password, confirm_password]):
            messages.error(request, "all Fields are required")
            return render(request, "auth/signup.html")
        
        if password != confirm_password:
            messages.error(request, "Passowrd and Confirm password didn't matched")
            return render(request, "auth/signup.html")
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "User Already exist")
            return render(request, "auth/signup.html")
        
        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
        )

        customer = Customer.objects.create(user = user)

        token_obj = EmailVerify.objects.create(user = user)

        send_mail(
            "Verify Email",
            f"This is your email verification url: {settings.APP_BASE_URL}/customers/verify-email/{token_obj.token}/",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, "Successfully Regisatered!, Please Check Inbox to verify email.")
        return redirect("customers:login")
    
class EmailVerifyView(View):
    def get(self, request, token):
        try:
            email_token = EmailVerify.objects.get(token=token)

            if not email_token.is_valid():
                messages.error(request, "This verification link is expired or already used!")
                return redirect("customers:login")

            customer = Customer.objects.get(user=email_token.user)
            customer.verification_status = True
            customer.save()

            email_token.is_used = True
            email_token.save()

            messages.success(request, "Account verified successfully. You can now login.")
            return redirect("customers:login")

        except EmailVerify.DoesNotExist:
            messages.error(request, "Invalid verification link")
            return redirect("customers:login")



class LoginView(View):
    def get(self, request):
        return render(request, "auth/login.html")

    def post(self, request):
        # 🔒 Clear any existing session
        if request.user.is_authenticated:
            logout(request)

        email = request.POST.get("email")
        password = request.POST.get("password")

        if not email or not password:
            messages.error(request, "Email and Password are required")
            return redirect("customers:login")

        user = authenticate(request, username=email, password=password)

        if user is None:
            messages.error(request, "Invalid Email or Password")
            return redirect("customers:login")

        try:
            customer = user.customer
        except Customer.DoesNotExist:
            messages.error(request, "Account not properly set up.")
            return redirect("customers:login")

        if not customer.verification_status:
            logout(request)
            messages.error(request, "Please verify your email before logging in.")
            return redirect("customers:login")

        login(request, user)
        messages.success(request, f"Welcome {customer}")
        return redirect("home")


    
class LogoutView(View):
    login_url = 'customers:login'

    def get(self, request):
        logout(request)
        messages.success(request, "Successfully Logged Out")
        return redirect("home")
    

class ForgotPasswordView(View):
    def get(self, request):
        return render(request, "auth/forgot-password.html")
    
    def post(self, request):
        email = request.POST.get("reset_email")

        user = User.objects.filter(email=email)

        if not user.exists():
            messages.error(request, "User Not Found")
            return render(request, "auth/forgot-password.html")
        
        token_obj = ResetPassword.objects.create(user = user.first())

        send_mail(
            "Reset Password",
            f"This is your password reset url: {settings.APP_BASE_URL}/customers/reset-password/{token_obj.token}/",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, "Password reset link sent to your email. Please check your inbox.")
        return redirect("customers:forgot_password")
    
class ResetPasswordView(View):
    def get(self, request, token):
        try:
            reset_token = ResetPassword.objects.get(token=token)
            if not reset_token.is_valid():
                messages.error(request, "This reset link is expired or been used!")
                return redirect("customers:forgot_password")

        except ResetPassword.DoesNotExist:
            messages.error(request, "Invalid Reset Link")

        return render(request, "auth/reset-password.html")
    
    def post(self, request, token):
        password = request.POST.get("password1")
        confirm_password = request.POST.get("password2")

        if not password and not confirm_password:
            messages.error(request, "Both fields are required")
            return redirect("customers:login")
        

        if password != confirm_password:
            messages.error(request, "Password didn't matched")
            return redirect("customers:login")
        

        if len(password) < 8 :
            messages.error(request, "Password must be at least 8 characters.")
            return redirect("customers:login")
        
        try:
            reset_token = ResetPassword.objects.get(token = token)
            if not reset_token.is_valid():
                messages.error(request, "This reset link is expired or been used!")
                return redirect("customers:forgot_password")
            
            user = reset_token.user
            user.set_password(password)
            user.save()

            reset_token.is_used = True
            reset_token.save()

            messages.success(request, "Password Reset Successful")
            return redirect("customers:login")

        except ResetPassword.DoesNotExist:
            messages.error(request, "Invalid Reset Link")

class CheckoutView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def get(self, request):
        try:
            customer = request.user.customer
        except:
            return redirect("cart")

        cart = Cart.objects.filter(customer=customer).first()

        if not cart or not cart.items.exists():
            return redirect("cart")

        addresses = customer.addresses.all() 

        context = {
            "cart": cart,
            "cart_items": cart.items.all(),
            "addresses": addresses,   
        }
        return render(request, "payment.html", context)

    
class AddAddressView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def get(self, request):
        return render(request, "add_address.html")

    def post(self, request):
        customer = request.user.customer

        if request.POST.get("setAsDefault"):
            Address.objects.filter(customer=customer, is_default=True).update(is_default=False)

        Address.objects.create(
            customer=customer,
            full_name=request.POST.get("fullName"),
            phone=request.POST.get("phoneNumber"),
            address_line1=request.POST.get("addressLine1"),
            address_line2=request.POST.get("addressLine2"),
            city=request.POST.get("city"),
            state=request.POST.get("state"),
            postal_code=request.POST.get("postalCode"),
            country=request.POST.get("country"),
            label=request.POST.get("addressLabel"),
            delivery_instructions=request.POST.get("deliveryInstructions"),
            is_default=True if request.POST.get("setAsDefault") else False,
        )
        messages.success(request, "Address added successfully!")
        return redirect("customers:address_book")
    
class EditAddressView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def get(self, request, id):
        address = get_object_or_404(
            Address,
            id=id,
            customer=request.user.customer
        )

        return render(request, "add_address.html", {
            "address": address,
            "is_edit": True
        })

    def post(self, request, id):
        address = get_object_or_404(
            Address,
            id=id,
            customer=request.user.customer
        )

        customer = request.user.customer

        # Handle default address
        if request.POST.get("setAsDefault"):
            Address.objects.filter(
                customer=customer,
                is_default=True
            ).exclude(id=address.id).update(is_default=False)
            address.is_default = True

        address.full_name = request.POST.get("fullName")
        address.phone = request.POST.get("phoneNumber")
        address.address_line1 = request.POST.get("addressLine1")
        address.address_line2 = request.POST.get("addressLine2")
        address.city = request.POST.get("city")
        address.state = request.POST.get("state")
        address.postal_code = request.POST.get("postalCode")
        address.country = request.POST.get("country")
        address.label = request.POST.get("addressLabel")
        address.delivery_instructions = request.POST.get("deliveryInstructions")

        address.save()

        messages.success(request, "Address updated successfully!")
        return redirect("customers:address_book")


class AddressBookView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def get(self, request):
        addresses = request.user.customer.addresses.all()
        return render(request, "address_book.html", {
            "addresses": addresses
        })
    

@login_required
def set_default_address(request, id):
    customer = request.user.customer

    Address.objects.filter(customer=customer, is_default=True).update(is_default=False)
    Address.objects.filter(id=id, customer=customer).update(is_default=True)

    messages.success(request, "Default address updated successfully!")
    return redirect("customers:address_book")

@login_required
def delete_address(request, id):
    Address.objects.filter(id=id, customer=request.user.customer).delete()
    messages.success(request, "Address deleted successfully!")
    return redirect("customers:address_book")

class PlaceOrderView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def post(self, request):
        customer = request.user.customer

        cart = Cart.objects.filter(customer=customer).first()
        if not cart or not cart.items.exists():
            return redirect("cart")

        address_id = request.POST.get("address_id")
        payment_method = request.POST.get("payment_method")

        if not address_id or not payment_method:
            return redirect("customers:checkout")

        address = get_object_or_404(Address, id=address_id, customer=customer)

        subtotal = cart.total_price
        shipping_cost = 0
        discount_amount = 0
        total = subtotal + shipping_cost - discount_amount

        # ==========================
        # CASH ON DELIVERY
        # ==========================
        if payment_method == "cod":
            with transaction.atomic():
                order = Order.objects.create(
                    customer=customer,
                    status=Order.Status.PENDING,
                    subtotal=subtotal,
                    shipping_cost=shipping_cost,
                    discount_amount=discount_amount,
                    total=total,
                )

                for item in cart.items.all():
                    OrderItem.objects.create(
                        order=order,
                        variant=item.product,
                        quantity=item.quantity,
                        unit_price=item.product.base_price
                    )

                cart.items.all().delete()

            return redirect("customers:order_success", order_id=order.id)

        # ==========================
        # SSLCOMMERZ (EasyCheckout)
        # ==========================
        elif payment_method == "sslcommerz":

            tran_id = f"TXN-{uuid.uuid4().hex[:10].upper()}"

            # 🔒 DB TRANSACTION (no external calls inside)
            with transaction.atomic():
                order = Order.objects.create(
                    customer=customer,
                    status=Order.Status.PENDING,
                    subtotal=subtotal,
                    shipping_cost=shipping_cost,
                    discount_amount=discount_amount,
                    total=total,
                )

                for item in cart.items.all():
                    OrderItem.objects.create(
                        order=order,
                        variant=item.product,
                        quantity=item.quantity,
                        unit_price=item.product.base_price
                    )

            # ✅ SSLCommerz EasyCheckout
            sslcommerz = SSLCOMMERZ({
                "store_id": settings.SSLCOMMERZ_STORE_ID,
                "store_pass": settings.SSLCOMMERZ_STORE_PASSWORD,
                "issandbox": settings.SSLCOMMERZ_IS_SANDBOX,
            })

            post_body = {
                "total_amount": float(order.total),
                "currency": "BDT",
                "tran_id": tran_id,

                "success_url": settings.SSLCOMMERZ_SUCCESS_URL,
                "fail_url": settings.SSLCOMMERZ_FAIL_URL,
                "cancel_url": settings.SSLCOMMERZ_CANCEL_URL,

                "emi_option": 0,

                "cus_name": address.full_name or "Guest",
                "cus_email": customer.user.email,
                "cus_phone": address.phone or "01700000000",
                "cus_add1": address.address_line1,
                "cus_add2": address.address_line2 or "",
                "cus_city": address.city or "Dhaka",
                "cus_state": address.state or "",
                "cus_postcode": address.postal_code or "",
                "cus_country": address.country or "Bangladesh",

                "shipping_method": "YES",
                "ship_name": address.full_name or "Guest",
                "ship_add1": address.address_line1,
                "ship_add2": address.address_line2 or "",
                "ship_city": address.city or "Dhaka",
                "ship_state": address.state or "",
                "ship_postcode": address.postal_code or "",
                "ship_country": address.country or "Bangladesh",

                "num_of_item": order.items.count(),
                "product_name": "Order Items",
                "product_category": "General",
                "product_profile": "general",
            }

            response = sslcommerz.createSession(post_body)

            if response.get("status") == "SUCCESS":
                return redirect(response["GatewayPageURL"])

            # If gateway init fails
            order.status = Order.Status.CANCELED
            order.save()

            return redirect("customers:checkout")

        return redirect("customers:checkout")
    
class OrderSuccessView(LoginRequiredMixin, View):
    def get(self, request, order_id):
        order = get_object_or_404(
            Order,
            id=order_id,
            customer=request.user.customer
        )

        return render(request, "order_success.html", {
            "order": order
        })

class ProfileView(LoginRequiredMixin, View):
    login_url = "customers:login"

    def get(self, request):
        user = request.user

        customer = getattr(user, "customer", None)

        orders = Order.objects.filter(customer=customer).order_by("-created_at")
        addresses = Address.objects.filter(customer=customer)

        context = {
            "user_obj": user,
            "customer": customer,
            "orders_count": orders.count(),
            "addresses_count": addresses.count(),
            "recent_orders": orders[:5],
        }

        return render(request, "profile.html", context)
    
class UpdateProfileView(LoginRequiredMixin, View):
    def post(self, request):
        user = request.user
        email = request.POST.get("email")
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = email
        if email:
            # Keep username aligned because login authenticates using the email value.
            user.username = email
        user.save()
        messages.success(request, "Profile updated successfully.")
        return redirect("customers:profile")


@login_required
def order_history(request):
    """
    Show logged-in user's order history
    """

    customer = request.user.customer

    orders = (
        Order.objects
        .filter(customer=customer)
        .prefetch_related("items", "items__variant")
        .order_by("-created_at")
    )

    context = {
        "orders": orders,
        "total_orders": orders.count(),
        "total_spent": orders.aggregate(
            total=Sum("total")
        )["total"] or 0,
        "delivered_count": orders.filter(
            status=Order.Status.DELIVERED
        ).count(),
    }

    return render(request, "order-history.html", context)

@login_required
def cancel_order(request, order_id):
    if request.method != "POST":
        return redirect("customers:order_history")

    order = get_object_or_404(
        Order,
        id=order_id,
        customer=request.user.customer
    )

    if order.status not in [
        Order.Status.PENDING,
        Order.Status.CONFIRMED
    ]:
        messages.error(request, "This order cannot be canceled.")
        return redirect("customers:order_history")

    order.status = Order.Status.CANCELED
    order.save(update_fields=["status"])

    messages.success(request, "Order canceled successfully.")
    return redirect("customers:order_history")

        





        
