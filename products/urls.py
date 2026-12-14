from django.urls import path

from .views import CreateProductView, UpdateProductView, DeleteProductView



app_name = 'products'

urlpatterns = [
    path('create/', CreateProductView.as_view(), name='create_product'),
    path('<slug:slug>/update/', UpdateProductView.as_view(), name='update_product'),
    path('<slug:slug>/delete/', DeleteProductView.as_view(), name='delete_product'),
]