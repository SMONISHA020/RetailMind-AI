from rest_framework import serializers

from .models import (
    AgentConversation,
    BusinessReport,
    Customer,
    Order,
    Prediction,
    Product,
    Sale,
)


class CustomerSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = Customer
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = '__all__'


class OrderSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    customer_id = serializers.CharField()

    class Meta:
        model = Order
        fields = '__all__'


class SaleSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    product_id = serializers.CharField()

    class Meta:
        model = Sale
        fields = '__all__'


class PredictionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = Prediction
        fields = '__all__'


class AgentConversationSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)
    user_id = serializers.CharField()

    class Meta:
        model = AgentConversation
        fields = '__all__'


class BusinessReportSerializer(serializers.ModelSerializer):
    id = serializers.CharField(read_only=True)

    class Meta:
        model = BusinessReport
        fields = '__all__'
