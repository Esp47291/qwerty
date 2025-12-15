from django.core.cache import cache
from .models import Product


def get_products_by_category(category_name):
    """Получение товаров по категории с кешированием"""
    cache_key = f'products_category_{category_name}'
    products = cache.get(cache_key)

    if not products:
        products = Product.objects.filter(
            category__name=category_name,
            is_published=True
        ).select_related('category', 'owner')
        cache.set(cache_key, products, 60 * 10)  # Кеш на 10 минут

    return products