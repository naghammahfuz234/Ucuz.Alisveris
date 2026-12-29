
import os
import django
import requests
from dotenv import load_dotenv

# .env dosyasını oku
load_dotenv()

# Django ayarlarını yükle
os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings"
)

django.setup()

# Scavio servisini içe aktar
from products.scavio_service import sync_trendyol_products


# Ürünleri Scavio üzerinden getir ve veritabanına kaydet
saved = sync_trendyol_products("iPhone 15")

print("--------------------------------")
print("Scavio bağlantısı başarılı!")
print("Kaydedilen ürün sayısı:", saved)
print("--------------------------------")
