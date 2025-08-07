from rest_framework.serializers import ModelSerializer
from .models import Cart, CartItem


class CartItemSerializer(ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'


class CartSerializer(ModelSerializer):
    class Meta:
        model = Cart
        fields = '__all__'

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        cart_items = CartItem.objects.filter(cart=instance)
        representation['items'] = CartItemSerializer(instance=cart_items, many=True).data
        return representation
