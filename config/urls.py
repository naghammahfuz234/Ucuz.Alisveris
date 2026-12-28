

from django.contrib import admin
from django.urls import path
from products import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home, name='home'),

    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    path(
        'favorilere-ekle/<int:product_id>/',
        views.add_to_favorites,
        name='add_to_favorites'
    ),

    path(
        'favoriler/',
        views.favorites,
        name='favorites'
    ),

    # Sepetim
    path(
        'sepet/',
        views.cart,
        name='cart'
    ),

    path(
        'sepete-ekle/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path(
        'sepetten-sil/<int:product_id>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),

    path(
        'sepet-guncelle/<int:product_id>/',
        views.update_cart,
        name='update_cart'
    ),


path(
    'fiyat-alarmi/<int:product_id>/',
    views.add_price_alert,
    name='add_price_alert'
),

path(
    'fiyat-alarimlarim/',
    views.price_alerts,
    name='price_alerts'
),




]
