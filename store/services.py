

from decimal import Decimal
from django.db import transaction
from .models import Customer, Order, OrderItem, Product


@transaction.atomic
def create_order(data):
    items = data.get("items", [])

    if not items:
        raise ValueError("Your order must contain at least one product.")

    if data.get("payment_method") != "COD":
        raise ValueError("Currently, only Cash on Delivery is supported.")

    # Validate quantities and reject duplicate product IDs.
    product_quantities = {}

    for item in items:
        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if not isinstance(product_id, int) or isinstance(product_id, bool) or product_id <= 0:
            raise ValueError("Invalid product ID.")

        if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")

        if product_id in product_quantities:
            raise ValueError("Duplicate products are not allowed.")

        product_quantities[product_id] = quantity

    # Lock and retrieve active products.
    products = Product.objects.select_for_update().filter(
        id__in=product_quantities.keys(),
        is_active=True
    )

    product_map = {product.id: product for product in products}

    # Verify availability and stock before creating the order.
    for product_id, quantity in product_quantities.items():
        product = product_map.get(product_id)

        if product is None:
            raise ValueError(f"Product {product_id} is unavailable.")

        if product.stock_quantity < quantity:
            raise ValueError(f"Insufficient stock for {product.name}.")

    # Calculate order subtotal.
    subtotal = Decimal("0.00")

    for product_id, quantity in product_quantities.items():
        product = product_map[product_id]
        subtotal += product.price * quantity

    shipping_charge = Decimal("0.00")

    # Create customer only after validation succeeds.
    customer = Customer.objects.create(
        name=data["name"],
        email=data.get("email", ""),
        phone=data["phone"]
    )

    order = Order.objects.create(
        customer=customer,
        shipping_address=data["shipping_address"],
        city=data["city"],
        state=data["state"],
        pincode=data["pincode"],
        payment_method=data["payment_method"],
        subtotal=subtotal,
        shipping_charge=shipping_charge,
        total_amount=subtotal + shipping_charge
    )

    # Create order items and reduce inventory.
    for product_id, quantity in product_quantities.items():
        product = product_map[product_id]

        OrderItem.objects.create(
            order=order,
            product=product,
            product_name=product.name,
            product_sku=product.sku,
            quantity=quantity,
            price_at_purchase=product.price,
            subtotal=product.price * quantity
        )

        product.stock_quantity -= quantity
        product.save(update_fields=["stock_quantity"])

    return order


@transaction.atomic
def cancel_order(order_id):
    # Lock the order while processing cancellation.
    order = Order.objects.select_for_update().get(id=order_id)

    # Prevent stock from being restored more than once.
    if order.stock_restored:
        return False

    # Do not cancel orders that have already been shipped or delivered.
    if order.status in ["SHIPPED", "DELIVERED"]:
        raise ValueError(
            "Shipped or delivered orders cannot be cancelled."
        )

    # Restore the stock for every item in the order.
    for item in order.items.select_related("product"):
        if item.product is None:
            raise ValueError(
                f"Product {item.product_sku} no longer exists. "
                "Stock must be reconciled manually."
            )

        product = Product.objects.select_for_update().get(
            id=item.product.id
        )

        product.stock_quantity += item.quantity
        product.save(update_fields=["stock_quantity"])

    # Mark the order as cancelled and stock as restored.
    order.status = "CANCELLED"
    order.stock_restored = True
    order.save(update_fields=[
        "status",
        "stock_restored",
        "updated_at"
    ])

    return True