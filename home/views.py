from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from django.http import StreamingHttpResponse
from pathlib import PurePosixPath
from urllib.parse import quote
from django.shortcuts import get_object_or_404
from services.custom_mixins import IsAdminUserMixin

from services.bucket import bucket
from . import tasks
from products.models.products import Product, Category
from orders.forms import CartAddForm


class HomeView(View):
    def get(self, request, category_slug=None):
        products = Product.objects.filter(available=True)
        categories = Category.objects.filter(is_sub=False)
        if category_slug:
            category = Category.objects.get(slug=category_slug)
            products = products.filter(category=category)
        return render(request,  'home/index.html', {"products": products, 'categories': categories})

class ProductDetailView(View):
    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug)
        form = CartAddForm()
        return render(request, 'home/detail.html', {'product':product, 'form': form})

class BucketHomeView(IsAdminUserMixin, View):

    template_name = 'home/bucket.html'

    def get(self, request):

        objects = tasks.get_all_bucket_objects()

        return render(
            request,
            self.template_name,
            {'objects': objects}
        )


class DeleteBucketObjectView(IsAdminUserMixin, View):

    def post(self, request, key):

        tasks.delete_object_task.delay(key)

        messages.info(
            request,
            'Your object has been queued for deletion.'
        )

        return redirect('home:bucket')

class DownloadBucketObjectView(IsAdminUserMixin, View):

    def get(self, request, key):

        result = bucket.get_object_stream(key)
        body = result['Body']

        def file_iterator():
            try:
                for chunk in body.iter_chunks(
                    chunk_size=1024 * 1024
                ):
                    if chunk:
                        yield chunk
            finally:
                body.close()

        filename = PurePosixPath(key).name

        response = StreamingHttpResponse(
            file_iterator(),
            content_type=result.get(
                'ContentType',
                'application/octet-stream'
            )
        )

        response['Content-Disposition'] = (
            f"attachment; filename*=UTF-8''{quote(filename)}"
        )

        return response