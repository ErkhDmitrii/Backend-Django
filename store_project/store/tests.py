from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Category, Subcategory, Product, Cart

class StoreAPITests(APITestCase):

    def setUp(self):
        # Создаем тестовые данные
        self.user = User.objects.create_user(username='testuser', password='testpassword')
        self.category = Category.objects.create(name='Еда')
        self.subcategory = Subcategory.objects.create(category=self.category, name='Фрукты')
        self.product = Product.objects.create(subcategory=self.subcategory, name='Яблоко', price=100.00)

    def test_get_categories(self):
        """Тест GET запроса: получение списка категорий"""
        url = reverse('category-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['name'], 'Еда')

    def test_post_cart_item(self):
        """Тест POST запроса: добавление товара в корзину"""
        self.client.force_authenticate(user=self.user)
        url = reverse('cart-items')
        data = {
            'product_id': self.product.id,
            'quantity': 2
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Проверяем, что товар действительно в корзине
        cart = Cart.objects.get(user=self.user)
        self.assertEqual(cart.items.count(), 1)
        self.assertEqual(cart.items.first().quantity, 2)
