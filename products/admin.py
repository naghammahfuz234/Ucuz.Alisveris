

from django.contrib import admin
from .models import Product, ProductOffer


class ProductOfferInline(admin.TabularInline):
    model = ProductOffer
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'store')
    inlines = [ProductOfferInline]


@admin.register(ProductOffer)
class ProductOfferAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'store',
        'price',
        'kargo_ucreti',
        'toplam_fiyat'
    )
