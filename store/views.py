
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse
from django.views.decorators.http import require_POST

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .cart import Cart
from .models import (
    Category,
    Customer,
    Enquiry,
    Order,
    OrderItem,
    Product,
)
from .serializers import (
    CategorySerializer,
    CheckoutSerializer,
    EnquirySerializer,
    ProductSerializer,
)
from .services import create_order

# --------------------------------------------------
# 1. HOMEPAGE
# --------------------------------------------------

def home(request):
    new_arrivals = Product.objects.filter(
        is_active=True,
        is_new_arrival=True
    ).order_by("-created_at")[:8]

    categories = Category.objects.all()

    return render(request, "store/home.html", {
        "new_arrivals": new_arrivals,
        "categories": categories,
    })


# --------------------------------------------------
# 2. CATEGORY PAGE
# --------------------------------------------------

def category_products(request, slug):
    category = get_object_or_404(Category, slug=slug)

    products = Product.objects.filter(
        category=category,
        is_active=True
    ).order_by("-created_at")

    return render(request, "store/category.html", {
        "category": category,
        "products": products,
    })


# --------------------------------------------------
# 3. PRODUCT DETAIL PAGE
# --------------------------------------------------

def product_detail(request, pk):
    product = get_object_or_404(
        Product,
        pk=pk,
        is_active=True
    )

    return render(request, "store/product_detail.html", {
        "product": product,
    })


# --------------------------------------------------
# 4. ADD PRODUCT TO SHOPPING BAG
# --------------------------------------------------

@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        messages.error(request, "Invalid quantity.")
        return redirect("product_detail", pk=product.id)

    if quantity < 1:
        messages.error(request, "Invalid quantity.")
        return redirect("product_detail", pk=product.id)

    cart = Cart(request)

    current_quantity = cart.cart.get(
        str(product.id), {}
    ).get("quantity", 0)

    if current_quantity + quantity > product.stock_quantity:
        messages.error(
            request,
            "Sorry, not enough stock available."
        )
        return redirect("product_detail", pk=product.id)

    cart.add(product, quantity)

    messages.success(
        request,
        "Product added to your shopping bag!"
    )

    return redirect("cart_detail")


# --------------------------------------------------
# 5. DISPLAY SHOPPING BAG
# --------------------------------------------------

def cart_detail(request):
    cart = Cart(request)

    return render(request, "store/cart.html", {
        "cart": cart,
    })


# --------------------------------------------------
# 6. UPDATE SHOPPING BAG QUANTITY
# --------------------------------------------------

@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    cart = Cart(request)

    if str(product.id) not in cart.cart:
        messages.error(
            request,
            "Product is not in your shopping bag."
        )
        return redirect("cart_detail")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        messages.error(request, "Invalid quantity.")
        return redirect("cart_detail")

    if quantity <= 0:
        cart.remove(product)
        messages.success(
            request,
            "Product removed from your shopping bag."
        )

    elif quantity > product.stock_quantity:
        messages.error(
            request,
            "Sorry, not enough stock available."
        )

    else:
        cart.update_quantity(product, quantity)
        messages.success(
            request,
            "Shopping bag updated successfully."
        )

    return redirect("cart_detail")


# --------------------------------------------------
# 7. REMOVE PRODUCT FROM SHOPPING BAG
# --------------------------------------------------

@require_POST
def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = Cart(request)
    cart.remove(product)

    messages.success(
        request,
        "Product removed from your shopping bag."
    )

    return redirect("cart_detail")



# --------------------------------------------------
# 7A. SHOPPING BAG API
# --------------------------------------------------

def get_cart_api_data(request):
    cart = Cart(request)
    items = []

    for item in cart:
        product = item["product"]

        image_url = None
        if product.main_image:
            image_url = request.build_absolute_uri(
                product.main_image.url
            )

        items.append({
            "product_id": product.id,
            "name": product.name,
            "sku": product.sku,
            "quantity": item["quantity"],
            "unit_price": str(item["price"]),
            "line_total": str(item["total_price"]),
            "stock_quantity": product.stock_quantity,
            "is_active": product.is_active,
            "image": image_url,
        })

    return {
        "items": items,
        "total_items": len(cart),
        "total_price": str(cart.get_total_price()),
    }


@api_view(["GET"])
@permission_classes([AllowAny])
def cart_api(request):
    return Response(get_cart_api_data(request))


@api_view(["POST"])
@permission_classes([AllowAny])
def cart_add_api(request):
    product_id = request.data.get("product_id")
    quantity = request.data.get("quantity", 1)

    if (
        not isinstance(product_id, int)
        or isinstance(product_id, bool)
        or product_id <= 0
    ):
        return Response(
            {"error": "Enter a valid product ID."},
            status=status.HTTP_400_BAD_REQUEST
        )

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        return Response(
            {"error": "Quantity must be a positive integer."},
            status=status.HTTP_400_BAD_REQUEST
        )

    product = Product.objects.filter(
        id=product_id,
        is_active=True
    ).first()

    if product is None:
        return Response(
            {"error": "Product is unavailable."},
            status=status.HTTP_404_NOT_FOUND
        )

    cart = Cart(request)

    current_quantity = cart.cart.get(
        str(product.id), {}
    ).get("quantity", 0)

    if current_quantity + quantity > product.stock_quantity:
        return Response(
            {"error": "Sorry, not enough stock available."},
            status=status.HTTP_400_BAD_REQUEST
        )

    cart.add(product, quantity)

    return Response({
        "message": "Product added to your shopping bag.",
        **get_cart_api_data(request),
    }, status=status.HTTP_200_OK)


@api_view(["PATCH"])
@permission_classes([AllowAny])
def cart_update_api(request, product_id):
    quantity = request.data.get("quantity")

    if (
        not isinstance(quantity, int)
        or isinstance(quantity, bool)
        or quantity <= 0
    ):
        return Response(
            {"error": "Quantity must be a positive integer."},
            status=status.HTTP_400_BAD_REQUEST
        )

    cart = Cart(request)

    if str(product_id) not in cart.cart:
        return Response(
            {"error": "Product is not in your shopping bag."},
            status=status.HTTP_404_NOT_FOUND
        )

    product = Product.objects.filter(
        id=product_id,
        is_active=True
    ).first()

    if product is None:
        return Response(
            {"error": "Product is unavailable."},
            status=status.HTTP_404_NOT_FOUND
        )

    if quantity > product.stock_quantity:
        return Response(
            {"error": "Sorry, not enough stock available."},
            status=status.HTTP_400_BAD_REQUEST
        )

    cart.update_quantity(product, quantity)

    return Response({
        "message": "Shopping bag updated successfully.",
        **get_cart_api_data(request),
    })


@api_view(["DELETE"])
@permission_classes([AllowAny])
def cart_remove_api(request, product_id):
    cart = Cart(request)

    if str(product_id) not in cart.cart:
        return Response(
            {"error": "Product is not in your shopping bag."},
            status=status.HTTP_404_NOT_FOUND
        )

    cart.cart.pop(str(product_id))
    cart.save()

    return Response({
        "message": "Product removed from your shopping bag.",
        **get_cart_api_data(request),
    })


# --------------------------------------------------
# 8. CHECKOUT API
# --------------------------------------------------

@api_view(["POST"])
@permission_classes([AllowAny])
def checkout_api(request):
    serializer = CheckoutSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    data = serializer.validated_data

    try:
        order = create_order(data)

    except ValueError as error:
        return Response(
            {"error": str(error)},
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        {
            "message": "Order placed successfully!",
            "order_number": str(order.order_number),
            "total_amount": str(order.total_amount),
            "payment_method": order.payment_method,
            "order_status": order.status,
        },
        status=status.HTTP_201_CREATED
    )


# --------------------------------------------------
# 9. CHECKOUT PAGE
# --------------------------------------------------

def checkout_page(request):
    cart = Cart(request)

    if len(cart) == 0:
        messages.error(
            request,
            "Your shopping bag is empty."
        )
        return redirect("cart_detail")

    if request.method == "POST":

        items = [
            {
                "product_id": item["product"].id,
                "quantity": item["quantity"],
            }
            for item in cart
        ]

        checkout_data = {
            "name": request.POST.get("name", "").strip(),
            "email": request.POST.get("email", "").strip(),
            "phone": request.POST.get("phone", "").strip(),
            "shipping_address": request.POST.get(
                "shipping_address", ""
            ).strip(),
            "city": request.POST.get("city", "").strip(),
            "state": request.POST.get("state", "").strip(),
            "pincode": request.POST.get("pincode", "").strip(),
            "payment_method": request.POST.get(
                "payment_method", "COD"
            ),
            "items": items,
        }

        serializer = CheckoutSerializer(data=checkout_data)

        if serializer.is_valid():

            try:
                order = create_order(serializer.validated_data)

                # Clear the bag only after successful order creation.
                request.session["cart"] = {}
                request.session.modified = True

                return redirect(
                    reverse(
                        "order_success",
                        args=[order.order_number]
                    )
                )

            except ValueError as error:
                messages.error(request, str(error))

        else:
            for field, errors in serializer.errors.items():
                messages.error(
                    request,
                    f"{field}: {', '.join(errors)}"
                )

    return render(request, "store/checkout.html")


# --------------------------------------------------
# 10. ORDER SUCCESS PAGE
# --------------------------------------------------

def order_success(request, order_number):
    order = get_object_or_404(
        Order,
        order_number=order_number
    )

    return render(request, "store/order_success.html", {
        "order": order,
    })


# --------------------------------------------------
# 11. CATEGORY API
# --------------------------------------------------

@api_view(["GET"])
def category_api(request):
    categories = Category.objects.all().order_by("name")

    serializer = CategorySerializer(
        categories,
        many=True,
        context={"request": request}
    )

    return Response(serializer.data)


# --------------------------------------------------
# 12. PRODUCT LIST API
# Search, filter, sort and pagination
# --------------------------------------------------

@api_view(["GET"])
def product_api(request):

    products = Product.objects.filter(
        is_active=True
    ).select_related(
        "category"
    ).prefetch_related(
        "images"
    )

    # Search by product name or description.
    search = request.query_params.get("search", "").strip()

    if search:
        products = products.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    # Filter by category slug.
    category = request.query_params.get("category")

    if category:
        products = products.filter(
            category__slug=category
        )

    # Filter by material.
    material = request.query_params.get(
        "material", ""
    ).strip().upper()

    if material:
        valid_materials = dict(Product.MATERIAL_CHOICES)

        if material not in valid_materials:
            return Response(
                {"error": "Invalid material filter."},
                status=status.HTTP_400_BAD_REQUEST
            )

        products = products.filter(material=material)

    # Filter by minimum and maximum price.
    min_price = request.query_params.get("min_price")
    max_price = request.query_params.get("max_price")

    try:
        min_value = (
            Decimal(min_price) if min_price is not None else None
        )
        max_value = (
            Decimal(max_price) if max_price is not None else None
        )

        if (
            min_value is not None and
            max_value is not None and
            min_value > max_value
        ):
            return Response(
                {"error": "min_price cannot exceed max_price."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if min_value is not None:
            products = products.filter(price__gte=min_value)

        if max_value is not None:
            products = products.filter(price__lte=max_value)

    except (InvalidOperation, ValueError, TypeError):
        return Response(
            {"error": "Enter valid numeric price filters."},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Sorting.
    # Supports both sort= and ordering=.
    sort = request.query_params.get(
        "sort",
        request.query_params.get("ordering", "newest")
    )

    sort_options = {
        "newest": "-created_at",
        "price_low": "price",
        "price_high": "-price",
        "name": "name",

        # Alternative ordering values.
        "price": "price",
        "-price": "-price",
        "-name": "-name",
        "created_at": "created_at",
        "-created_at": "-created_at",
    }

    if sort not in sort_options:
        return Response(
            {
                "error": (
                    "Invalid sort option. Use newest, price_low, "
                    "price_high, name, price or -price."
                )
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    products = products.order_by(sort_options[sort])

    # Pagination: 12 products per page.
    paginator = PageNumberPagination()
    paginator.page_size = 12

    result_page = paginator.paginate_queryset(
        products,
        request
    )

    serializer = ProductSerializer(
        result_page,
        many=True,
        context={"request": request}
    )

    return paginator.get_paginated_response(serializer.data)


# --------------------------------------------------
# 13. INDIVIDUAL PRODUCT DETAIL API
# --------------------------------------------------

@api_view(["GET"])
def product_detail_api(request, pk):
    product = get_object_or_404(
        Product.objects.prefetch_related("images"),
        pk=pk,
        is_active=True
    )

    serializer = ProductSerializer(
        product,
        context={"request": request}
    )

    return Response(serializer.data)

@api_view(["POST"])
@permission_classes([AllowAny])
def enquiry_api(request):
    serializer = EnquirySerializer(data=request.data)

    if serializer.is_valid():
        enquiry = serializer.save()

        return Response(
            {
                "message": "Your enquiry has been submitted successfully.",
                "enquiry_id": enquiry.id,
            },
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )