# serializers.py
from rest_framework import serializers
from .models import Product, StockTransaction, StockDetail

from django.db.models import Sum, Case, When, IntegerField

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"

class StockDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockDetail
        fields = ['product', 'quantity']


class StockTransactionSerializer(serializers.ModelSerializer):
    details = StockDetailSerializer(many=True)

    class Meta:
        model = StockTransaction
        fields = ['id', 'transaction_type', 'remarks', 'details', 'date']

    def validate(self, data):
        transaction_type = data.get('transaction_type')
        details = data.get('details')

        if transaction_type == 'OUT':
            for detail in details:
                product = detail['product']
                quantity = detail['quantity']

                # Get current stock
                stock_in = StockDetail.objects.filter(
                    product=product,
                    transaction__transaction_type='IN'
                ).aggregate(total=Sum('quantity'))['total'] or 0

                stock_out = StockDetail.objects.filter(
                    product=product,
                    transaction__transaction_type='OUT'
                ).aggregate(total=Sum('quantity'))['total'] or 0

                current_stock = stock_in - stock_out

                if quantity > current_stock:
                    raise serializers.ValidationError(
                        f"Not enough stock for '{product.name}'. "
                        f"Available: {current_stock}, requested: {quantity}"
                    )
        return data

    def create(self, validated_data):
        details_data = validated_data.pop('details')
        transaction = StockTransaction.objects.create(**validated_data)
        for detail in details_data:
            StockDetail.objects.create(transaction=transaction, **detail)
        return transaction
