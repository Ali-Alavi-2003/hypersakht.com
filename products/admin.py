from django.contrib import admin

from .models.products import Product
from .models.categories import Category

# Register your models here.

admin.site.register(Product)
admin.site.register(Category)