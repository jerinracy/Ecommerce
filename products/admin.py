from django.contrib import admin
from .models import Category, Product, ProductImage, ProductVariant, CartItem, Cart
# Register your models here.

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(ProductImage)
admin.site.register(ProductVariant)
admin.site.register(Cart)
admin.site.register(CartItem)




