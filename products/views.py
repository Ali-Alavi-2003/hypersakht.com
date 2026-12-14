from django.views.generic import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseRedirect
from slugify import slugify
from django.contrib.auth.mixins import UserPassesTestMixin

from .forms.products import CreateUpdateProductForm
from .models.products import Product
# Create your views here.


class CreateProductView(LoginRequiredMixin, CreateView):
    def generate_unique_slug(self, name):
        base_slug = slugify(name)
        slug = base_slug
        counter = 2

        while Product.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{counter}'
            counter += 1

        return slug
    
    template_name = 'products/create-products.html'    
    form_class = CreateUpdateProductForm
    # success_url = reverse_lazy('home:home')
    def form_valid(self, form):
        product = form.save(commit=False)
        product.slug = self.generate_unique_slug(product.name)
        product.save()
        return HttpResponseRedirect(product.get_absolute_url())



class UpdateProductView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Product
    template_name = 'products/update-products.html'
    form_class = CreateUpdateProductForm

    def test_func(self):
        return self.request.user.is_admin


class DeleteProductView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Product
    template_name = 'products/delete-products.html'
    success_url = '/'

    def test_func(self):
        return self.request.user.is_admin