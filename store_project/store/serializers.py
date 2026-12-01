from rest_framework import serializers
from .models import Category, Subcategory, Product, Cart, CartItem

class SubcategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subcategory
        fields = ['id', 'name', 'slug', 'image']

class CategorySerializer(serializers.ModelSerializer):
    subcategories = SubcategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'image', 'subcategories']

class ProductSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='subcategory.category.name', read_only=True)
    subcategory = serializers.CharField(source='subcategory.name', read_only=True)
    images = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'category', 'subcategory', 'price', 'images']

    def get_images(self, obj) -> list:
        # Возвращаем список URL картинок в 3-х размерах
        request = self.context.get('request')
        images = []
        if obj.image_small:
            images.append(request.build_absolute_uri(obj.image_small.url))
        if obj.image_medium:
            images.append(request.build_absolute_uri(obj.image_medium.url))
        if obj.image_large:
            images.append(request.build_absolute_uri(obj.image_large.url))
        return images

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity']

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_items = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_items', 'total_price']

    def get_total_items(self, obj) -> int:
        return sum(item.quantity for item in obj.items.all())

    def get_total_price(self, obj) -> float:
        return sum(item.product.price * item.quantity for item in obj.items.all())
