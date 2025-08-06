# views.py
from rest_framework import viewsets
from django.shortcuts import render
from django.db.models import Sum, Case, When, IntegerField
from rest_framework.permissions import AllowAny
from .models import Product, StockTransaction, StockDetail
from .serializers import ProductSerializer, StockTransactionSerializer

# REST API for Product
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

# REST API for Transactions (IN/OUT)
class StockTransactionViewSet(viewsets.ModelViewSet):
    queryset = StockTransaction.objects.all().order_by('-date')
    serializer_class = StockTransactionSerializer
    permission_classes = [AllowAny]

# Web UI: Show Inventory
def inventory_view(request):
    # Annotate stock_in and stock_out per product
    products = Product.objects.all().annotate(
        stock_in=Sum(
            Case(
                When(stockdetail__transaction__transaction_type='IN', then='stockdetail__quantity'),
                output_field=IntegerField()
            )
        ),
        stock_out=Sum(
            Case(
                When(stockdetail__transaction__transaction_type='OUT', then='stockdetail__quantity'),
                output_field=IntegerField()
            )
        )
    )

    inventory = []
    for product in products:
        in_qty = product.stock_in or 0
        out_qty = product.stock_out or 0
        inventory.append({
            'product': product,
            'quantity': in_qty - out_qty
        })

    return render(request, 'inventory/inventory.html', {'inventory': inventory})
