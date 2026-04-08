from products.models import Category
from products.views import get_cart

def categories_menu(request):
    categories = Category.objects.filter(
        parent__isnull=True,
        is_active=True
    ).prefetch_related('children')

    return {
        'menu_categories': categories
    }

def cart_processor(request):
    try:
        return {"cart": get_cart(request)}
    except:
        return {"cart": None}