# urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, StockTransactionViewSet, inventory_view

router = DefaultRouter()
router.register('products', ProductViewSet)
router.register('transactions', StockTransactionViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('', inventory_view),
]
