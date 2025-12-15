from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseForbidden
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.core.cache import cache
from django.utils.decorators import method_decorator  # ДОБАВЬТЕ ЭТОТ ИМПОРТ!
from django.views.decorators.cache import cache_page  # ДОБАВЬТЕ ЭТОТ ИМПОРТ!
from .models import Product, Category


# FBV (Function-Based Views)
def home(request):
    """Главная страница со списком товаров"""
    products = Product.objects.filter(is_published=True)[:6]  # Показываем только 6 последних товаров
    context = {'products': products}
    return render(request, 'catalog/home.html', context)


def contacts(request):
    """Страница контактов"""
    return render(request, 'catalog/contacts.html')


def product_list(request):
    """Список всех опубликованных товаров с кешированием"""
    cache_key = 'product_list_published'

    # Пытаемся получить данные из кеша
    products = cache.get(cache_key)

    if not products:
        # Если нет в кеше — получаем из БД
        products = Product.objects.filter(is_published=True).select_related('owner')
        # Сохраняем в кеш на 600 секунд (10 минут)
        cache.set(cache_key, products, 600)

    return render(request, 'catalog/product_list.html', {'products': products})


# CBV (Class-Based Views)

class ProductListView(ListView):
    """Класс-представление для списка товаров"""
    model = Product
    template_name = 'catalog/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.filter(is_published=True)

    @method_decorator(cache_page(60 * 10))  # Кешируем на 10 минут
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


class ProductDetailView(DetailView):
    """Детальная страница товара - доступна всем"""
    model = Product
    template_name = 'catalog/product_detail.html'
    context_object_name = 'product'

    @method_decorator(cache_page(60 * 5))  # Кешируем на 5 минут
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


class ProductCreateView(LoginRequiredMixin, CreateView):
    """Создание товара - только для авторизованных"""
    model = Product
    template_name = 'catalog/product_form.html'
    fields = ['name', 'description', 'image', 'category', 'purchase_price', 'is_published']
    success_url = reverse_lazy('catalog:product_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ProductUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование товара - только для авторизованных"""
    model = Product
    template_name = 'catalog/product_form.html'
    fields = ['name', 'description', 'image', 'category', 'purchase_price', 'is_published']
    success_url = reverse_lazy('catalog:product_list')

    def get_queryset(self):
        # Пользователь может редактировать только свои товары
        return super().get_queryset().filter(owner=self.request.user)


class ProductDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление товара - только для авторизованных"""
    model = Product
    template_name = 'catalog/product_confirm_delete.html'
    success_url = reverse_lazy('catalog:product_list')

    def get_queryset(self):
        # Пользователь может удалять только свои товары
        return super().get_queryset().filter(owner=self.request.user)


# Дополнительные представления для категорий

class CategoryListView(ListView):
    """Список категорий"""
    model = Category
    template_name = 'catalog/category_list.html'
    context_object_name = 'categories'


class CategoryDetailView(DetailView):
    """Товары в конкретной категории"""
    model = Category
    template_name = 'catalog/category_detail.html'
    context_object_name = 'category'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['products'] = self.object.products.filter(is_published=True)
        return context

    @method_decorator(cache_page(60 * 10))  # Кешируем на 10 минут
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)