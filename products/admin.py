
from django.contrib import admin, messages
from django.urls import path
from django.shortcuts import render, redirect

from .models import Product, ProductOffer
from .scavio_service import sync_trendyol_products


class ProductOfferInline(admin.TabularInline):
    model = ProductOffer
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = ('name', 'price', 'store')
    inlines = [ProductOfferInline]

    change_list_template = 'admin/products/product/change_list.html'

    def get_urls(self):
        urls = super().get_urls()

        custom_urls = [
            path(
                'sync-trendyol/',
                self.admin_site.admin_view(self.sync_trendyol),
                name='sync_trendyol'
            ),
        ]

        return custom_urls + urls

    def sync_trendyol(self, request):

        if request.method == 'POST':

            query = request.POST.get('query', '').strip()

            if not query:
                self.message_user(
                    request,
                    'Lütfen ürün adı girin.',
                    level=messages.ERROR
                )
                return redirect('../sync-trendyol/')

            try:
                count = sync_trendyol_products(query)

                self.message_user(
                    request,
                    f'{count} ürün başarıyla güncellendi.',
                    level=messages.SUCCESS
                )

            except Exception as e:
                self.message_user(
                    request,
                    f'Hata oluştu: {e}',
                    level=messages.ERROR
                )

            return redirect('../')

        context = {
            **self.admin_site.each_context(request),
            'title': 'Trendyol Ürünlerini Güncelle',
        }

        return render(
            request,
            'admin/sync_trendyol.html',
            context
        )


@admin.register(ProductOffer)
class ProductOfferAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'store',
        'price',
        'kargo_ucreti',
        'toplam_fiyat'
    )
