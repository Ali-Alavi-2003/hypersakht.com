from django.contrib import admin

from .models.products import Product
from .models.categories import Category

# Register your models here.

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    raw_id_fields = ('category',)
admin.site.register(Category)