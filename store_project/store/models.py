from django.db import models
from django.utils.text import slugify
from django.core.files.base import ContentFile
from PIL import Image
from io import BytesIO

class Category(models.Model):

    class Meta:
        ordering = ['id']

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    image = models.ImageField(upload_to='categories/')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Subcategory(models.Model):

    class Meta:
        ordering = ['id']

    category = models.ForeignKey(Category, related_name='subcategories', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    image = models.ImageField(upload_to='subcategories/')

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.category.name} - {self.name}"

class Product(models.Model):

    class Meta:
        ordering = ['id']

    subcategory = models.ForeignKey(Subcategory, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Исходное изображение
    image = models.ImageField(upload_to='products/original/', blank=True, null=True)
    # Изображения в 3-х размерах
    image_small = models.ImageField(upload_to='products/small/', blank=True, null=True)
    image_medium = models.ImageField(upload_to='products/medium/', blank=True, null=True)
    image_large = models.ImageField(upload_to='products/large/', blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
            
        super().save(*args, **kwargs)

        # Логика изменения размеров (если загружено новое оригинальное изображение)
        if self.image and not self.image_small:
            img = Image.open(self.image.path)
            
            # Small
            img_small = img.copy()
            img_small.thumbnail((100, 100))
            img_small_io = BytesIO()
            img_small.save(img_small_io, format='JPEG')
            self.image_small.save(f"{self.slug}_small.jpg", ContentFile(img_small_io.getvalue()), save=False)

            # Medium
            img_medium = img.copy()
            img_medium.thumbnail((300, 300))
            img_medium_io = BytesIO()
            img_medium.save(img_medium_io, format='JPEG')
            self.image_medium.save(f"{self.slug}_medium.jpg", ContentFile(img_medium_io.getvalue()), save=False)

            # Large
            img_large = img.copy()
            img_large.thumbnail((800, 800))
            img_large_io = BytesIO()
            img_large.save(img_large_io, format='JPEG')
            self.image_large.save(f"{self.slug}_large.jpg", ContentFile(img_large_io.getvalue()), save=False)

            super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Cart(models.Model):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product') # Один продукт - одна запись с количеством

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
