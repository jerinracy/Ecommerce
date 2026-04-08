from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from django.views.generic import ListView, DetailView, TemplateView
# from django.db import transaction
from django.db.models import Q
from .models import Category, Product, Cart, CartItem


def get_cart(request):
    """
    Returns the active cart for the current user or session
    """

    if request.user.is_authenticated:
        customer = request.user.customer

        cart, _ = Cart.objects.get_or_create(
            customer=customer
        )
        return cart

    if not request.session.session_key:
        request.session.create()

    cart, _ = Cart.objects.get_or_create(
        session_id=request.session.session_key
    )
    return cart


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    return render(request, 'shop/category.html', {'category': category})


class ProductListView(ListView):
    model = Product
    template_name = "dashboard.html"
    context_object_name = "products"
    paginate_by = 4

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True)

        category_slug = self.request.GET.get("category")

        if category_slug:
            queryset = queryset.filter(
                Q(category__slug=category_slug) |
                Q(category__parent__slug=category_slug)
            )

        return queryset.select_related("category").prefetch_related("images")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["selected_category"] = self.request.GET.get("category")
        context["total_products"] = context["paginator"].count
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = "product-details.html"
    context_object_name = "product"

    def get_queryset(self):
        return super().get_queryset().prefetch_related("images")


class AddToCartView(View):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        cart = get_cart(request)

        quantity = int(request.POST.get("quantity", 1))

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if created:
            cart_item.quantity = quantity
            messages.success(request, f"{product.name} added to cart successfully!")
        else:
            cart_item.quantity += quantity
            messages.success(request, f"{product.name} quantity updated in cart!")

        cart_item.save()

        return redirect(request.META.get("HTTP_REFERER", "product_list"))


class CartDetailView(TemplateView):
    template_name = "cart.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cart"] = get_cart(self.request)
        return context


class UpdateCartItemView(View):
    def post(self, request, item_id):
        cart = get_cart(request)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)

        action = request.POST.get("action")

        if action == "increase":
            item.quantity += 1
            item.save()
            messages.success(request, f"{item.product.name} quantity updated!")

        elif action == "decrease":
            item.quantity -= 1
            if item.quantity <= 0:
                item.delete()
                messages.success(request, f"{item.product.name} removed from cart!")
            else:
                item.save()
                messages.success(request, f"{item.product.name} quantity updated!")

        return redirect("cart_detail")


class RemoveCartItemView(View):
    def post(self, request, item_id):
        cart = get_cart(request)
        item = get_object_or_404(CartItem, id=item_id, cart=cart)
        product_name = item.product.name
        item.delete()
        messages.success(request, f"{product_name} removed from cart!")
        return redirect("cart_detail")
