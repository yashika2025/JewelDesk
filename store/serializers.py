
from rest_framework import serializers
from .models import Category, Product, ProductImage, Enquiry

class CheckoutItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1)


class CheckoutSerializer(serializers.Serializer):

    name = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20)

    shipping_address = serializers.CharField()
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    pincode = serializers.CharField(max_length=10)

    payment_method = serializers.ChoiceField(
        choices=["COD"]
    )

    items = CheckoutItemSerializer(many=True)

    def validate_phone(self, value):
        value = value.strip()

        if not value.isdigit() or not 10 <= len(value) <= 15:
            raise serializers.ValidationError(
                "Enter a valid phone number."
            )

        return value

    def validate_pincode(self, value):
        value = value.strip()

        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError(
                "Enter a valid 6-digit Indian PIN code."
            )

        return value

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError(
                "Your order must contain at least one product."
            )

        product_ids = [item["product_id"] for item in items]

        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError(
                "Duplicate products are not allowed."
            )

        return items

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
        ]

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = [
            "id",
            "image",
            "alt_text",
            "sort_order",
        ]

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "sku",
            "category",
            "description",
            "material",
            "purity",
            "weight",
            "price",
            "stock_quantity",
            "main_image",
            "images",
            "is_new_arrival",
            "created_at",
        ]

class EnquirySerializer(serializers.ModelSerializer):

    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Enquiry
        fields = [
            "id",
            "name",
            "phone",
            "email",
            "subject",
            "message",
            "product",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_phone(self, value):
        value = value.strip()

        if not value.isdigit() or not 10 <= len(value) <= 15:
            raise serializers.ValidationError(
                "Enter a valid phone number."
            )

        return value

    def validate_message(self, value):
       value = value.strip()

       if len(value) < 10:
           raise serializers.ValidationError(
              "Please enter a message with at least 10 characters."
        )

       return value