
from django.db import models


class Product(models.Model):

    name = models.CharField(max_length=200)

    category = models.CharField(
        max_length=100,
        default='Diğer'
    )

    description = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    store = models.CharField(max_length=100)

    image = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def en_ucuz_fiyat(self):
        return min(
            self.offers.all(),
            key=lambda offer: offer.toplam_fiyat,
            default=None
        )


class ProductOffer(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='offers'
    )

    store = models.CharField(max_length=100)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    kargo_ucreti = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    product_url = models.URLField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def toplam_fiyat(self):
        return self.price + self.kargo_ucreti

    def __str__(self):
        return f"{self.product.name} - {self.store}"


class PriceAlert(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='price_alerts'
    )

    target_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    is_triggered = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.product.name} - {self.target_price} TL"
