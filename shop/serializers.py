from rest_framework import serializers
from django.contrib.auth.models import User

from .models import (
    Product,
    Category,
    Campaign,
    CampaignProduct,
    OrderItem,
    Order,
    Coupon
)

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class CampaignSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class CampaignProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = CampaignProduct
        fields = '__all__'

class OrderCreateSerializer(serializers.Serializer):
    class OrderItemInputSerializer(serializers.Serializer):
        product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
        quantity = serializers.IntegerField(min_value=1)

    items = OrderItemInputSerializer(many=True)
    coupon = serializers.CharField(required=False, allow_blank=True)

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ["id", "product", "quantity", "unit_price"]
        read_only_fields = fields

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    class Meta:
        model = Order
        fields = [
            "id",
            "status",
            "items",
            "original_amount",
            "final_amount",
            "discount_description",
            "created_at",
            "expires_at",
        ]
        read_only_fields = fields

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = "__all__"

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campaign
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only='True', min_length=8)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user