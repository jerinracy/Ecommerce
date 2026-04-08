from django.urls import path
from . import views
from .sslcommerz_service import SSLCommerzSuccessView, SSLCommerzCancelView, SSLCommerzFailView

app_name = "customers"

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("register/", views.RegisterView.as_view(), name="signup"),
    path("logout/", views.LogoutView.as_view(), name="logout"),
    path("forgot-password/", views.ForgotPasswordView.as_view(), name="forgot_password"),
    path('reset-password/<uuid:token>/', views.ResetPasswordView.as_view(), name='reset_password'),
    path('verify-email/<uuid:token>/', views.EmailVerifyView.as_view(), name='email_verify'),
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    path("addresses/add/", views.AddAddressView.as_view(), name="add_address"),
    path("addresses/", views.AddressBookView.as_view(), name="address_book"),
    path("addresses/<int:id>/edit/", views.EditAddressView.as_view(), name="edit_address"),
    path("addresses/<int:id>/set-default/", views.set_default_address, name="set_default_address"),
    path("addresses/<int:id>/delete/", views.delete_address, name="delete_address"),
    path("place-order/", views.PlaceOrderView.as_view(), name="place_order"),
    path("order-success/<int:order_id>/", views.OrderSuccessView.as_view(), name="order_success"),

    path("payment/success/", SSLCommerzSuccessView.as_view(), name="ssl_success"),
    path("payment/fail/", SSLCommerzFailView.as_view(), name="ssl_fail"),
    path("payment/cancel/", SSLCommerzCancelView.as_view(), name="ssl_cancel"),

    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/update", views.UpdateProfileView.as_view(), name="update_profile"),

    path("history/", views.order_history, name="order_history"),
    path("cancel/<int:order_id>/", views.cancel_order, name="cancel_order"),
]
