from django.forms import ModelForm

from ..models.products import Product


class CreateUpdateProductForm(ModelForm):
    class Meta:
        model = Product
        fields = ('category', 'name', 'image', 'description', 'price', 'available')