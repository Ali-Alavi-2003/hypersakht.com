from core.models import BaseModel, models
from .categories import Category
from django.urls import reverse


class Product(BaseModel):
    category = models.ForeignKey(
        Category,
        on_delete= models.CASCADE,
        related_name='products',
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200,
        unique=True,
    )
    image = models.ImageField(
        upload_to='products_img/%Y/%m/'
    )
    description = models.TextField()
    price = models.IntegerField()
    available = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ('name',)

    def __str__(self):
        return self.name


    def get_absolute_url(self):
        return reverse("home:product_detail", args=[self.slug])
    