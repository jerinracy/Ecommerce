from django.urls import path
from . import views

urlpatterns = [
    path("", views.ProductListView.as_view(), name="product_list"),
    path("<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"),
    path("add/<int:product_id>/", views.AddToCartView.as_view(), name="add_to_cart"),
    path("cart/", views.CartDetailView.as_view(), name="cart_detail"),
    path("update/<int:item_id>/", views.UpdateCartItemView.as_view(), name="update_cart_item"),
    path("remove/<int:item_id>/", views.RemoveCartItemView.as_view(), name="remove_cart_item"),
    

]
