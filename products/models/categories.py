from django.db import models
from core.models import BaseModel
from django.urls import reverse

# Create your models here.


class Category(BaseModel):
    sub_category = models.ForeignKey(
        'self',
        on_delete= models.CASCADE,
        related_name='subcategory',
        null=True,
        blank=True,
    )
    is_sub = models.BooleanField(default=False,)
    name = models.CharField(max_length=200)
    slug = models.SlugField(
        max_length=200,
        unique=True,
    )

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ('id',)

    def __str__(self):
        if self.sub_category:
            return f'{self.name} : {self.sub_category}'
        return self.name


    def get_absolute_url(self):
        return reverse("home:category_filter", args=[self.slug])