from django.shortcuts import render, redirect
from django.views import View
from django.shortcuts import get_object_or_404
from django.contrib import messages


from products.models.products import Product
from . import tasks

# Create your views here.

class HomeView(View):
    def get(self, request):
        products = Product.objects.filter(available=True)
        return render(request,  'home/index.html', {"products": products})

class ProductDetailView(View):
    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug)
        return render(request, 'home/detail.html', {'product':product})


class BucketHomeView(View):
    template_name = 'home/bucket.html'
    def get(self, request):
        objects = tasks.get_all_bucket_objects()
        return render(request, self.template_name, {'objects': objects})


class DeleteBucketObjectView(View):
    def get(self, request, key):
        tasks.delete_object_task.delay(key)
        messages.success(request, 'your object will be deleted soon.')
        return redirect('home:bucket')