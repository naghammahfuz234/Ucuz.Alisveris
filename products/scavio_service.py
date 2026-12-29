
import os
import requests

from decimal import Decimal
from django.db import transaction

from .models import Product, ProductOffer


def sync_trendyol_products(query):
    api_key = os.getenv("SCAVIO_API_KEY")

    if not api_key:
        raise ValueError("Scavio API Key bulunamadı!")

    url = "https://api.scavio.dev/api/v1/trendyol/search"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "query": query,
        "country": "tr",
        "language": "tr"
    }

    response = requests.post(
        url,
        headers=headers,
        json=data,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()
    products = result.get("data", {}).get("items", [])

    saved_count = 0

    with transaction.atomic():

        for item in products:

            name = item.get("name")
            price = item.get("price")

            if not name or price is None:
                continue

            brand = item.get("brand") or {}
            category = item.get("category") or {}

            product, created = Product.objects.get_or_create(
                name=name,
                defaults={
                    "category": category.get("name") or "Diğer",
                    "description": brand.get("name", ""),
                    "price": Decimal(str(price)),
                    "store": "Trendyol",
                    "image": item.get("image") or ""
                }
            )

            if not created:
                product.price = Decimal(str(price))
                product.image = item.get("image") or product.image
                product.save(update_fields=["price", "image"])

            ProductOffer.objects.update_or_create(
                product=product,
                store="Trendyol",
                defaults={
                    "price": Decimal(str(price)),
                    "kargo_ucreti": Decimal("0"),
                    "product_url": item.get("url") or ""
                }
            )

            saved_count += 1

    return saved_count
