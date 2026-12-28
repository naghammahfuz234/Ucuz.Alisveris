

from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, ProductOffer, PriceAlert


# Ana Sayfa
def home(request):

    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '')

    products = Product.objects.prefetch_related('offers').all()

    if query:
        products = products.filter(
            name__icontains=query
        ) | products.filter(
            description__icontains=query
        )

    if selected_category:
        products = products.filter(
            category=selected_category
        )

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()

    context = {
        'products': products.distinct(),
        'query': query,
        'categories': categories,
        'selected_category': selected_category
    }

    return render(request, 'products/home.html', context)


# Ürün Detay Sayfası
def product_detail(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    offers = list(
        product.offers.filter(price__isnull=False)
    )

    offers.sort(
        key=lambda offer: offer.toplam_fiyat
    )

    en_ucuz_fiyat = offers[0] if offers else None
    en_pahali_fiyat = offers[-1] if offers else None

    tasarruf = (
        en_pahali_fiyat.toplam_fiyat -
        en_ucuz_fiyat.toplam_fiyat
        if en_ucuz_fiyat and en_pahali_fiyat
        else 0
    )

    context = {
        'product': product,
        'offers': offers,
        'en_ucuz_fiyat': en_ucuz_fiyat,
        'en_pahali_fiyat': en_pahali_fiyat,
        'tasarruf': tasarruf,
    }

    return render(
        request,
        'products/product_detail.html',
        context
    )


# Favorilere Ürün Ekleme
def add_to_favorites(request, product_id):

    favorites = request.session.get('favorites', [])

    if product_id not in favorites:
        favorites.append(product_id)

    request.session['favorites'] = favorites

    return redirect('favorites')


# Favoriler Sayfası
def favorites(request):

    favorite_ids = request.session.get('favorites', [])

    products = Product.objects.filter(id__in=favorite_ids)

    return render(
        request,
        'products/favorites.html',
        {'products': products}
    )


# Sepete Ürün Ekleme
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})

    product_id = str(product.id)

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session['cart'] = cart

    return redirect('cart')


# Sepetim Sayfası
def cart(request):

    cart_data = request.session.get('cart', {})

    products = Product.objects.filter(
        id__in=cart_data.keys()
    )

    cart_items = []
    total = 0

    for product in products:

        quantity = cart_data[str(product.id)]

        offers = list(
            product.offers.filter(price__isnull=False)
        )

        offers.sort(
            key=lambda offer: offer.toplam_fiyat
        )

        if offers:
            unit_price = offers[0].toplam_fiyat
        else:
            unit_price = 0

        subtotal = unit_price * quantity

        total += subtotal

        cart_items.append({
            'product': product,
            'quantity': quantity,
            'unit_price': unit_price,
            'subtotal': subtotal,
        })

    context = {
        'cart_items': cart_items,
        'total': total,
    }

    return render(
        request,
        'products/cart.html',
        context
    )


# Sepetten Ürün Silme
def remove_from_cart(request, product_id):

    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session['cart'] = cart

    return redirect('cart')


# Ürün Miktarını Güncelleme
def update_cart(request, product_id):

    cart = request.session.get('cart', {})

    product_id = str(product_id)

    if product_id in cart:

        quantity = int(request.POST.get('quantity', 1))

        if quantity > 0:
            cart[product_id] = quantity
        else:
            del cart[product_id]

    request.session['cart'] = cart

    return redirect('cart')

# Fiyat Alarmı Oluşturma
def add_price_alert(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':

        target_price = request.POST.get('target_price')

        if target_price:

            PriceAlert.objects.create(
                product=product,
                target_price=target_price
            )

    return redirect('product_detail', product_id=product.id)



# Fiyat Alarmlarım
def price_alerts(request):

    alerts = PriceAlert.objects.select_related(
        'product'
    ).prefetch_related(
        'product__offers'
    ).order_by('-created_at')

    for alert in alerts:

        offers = list(alert.product.offers.all())

        if offers:

            cheapest_offer = min(
                offers,
                key=lambda offer: offer.toplam_fiyat
            )

            current_price = cheapest_offer.toplam_fiyat

            if current_price <= alert.target_price:
                if not alert.is_triggered:
                    alert.is_triggered = True
                    alert.save(update_fields=['is_triggered'])

            alert.current_price = current_price

        else:
            alert.current_price = None

    return render(
        request,
        'products/price_alerts.html',
        {'alerts': alerts}
    )
