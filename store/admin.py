
from django.contrib import admin
from .models import Category, Product, ProductImage, Enquiry
from .models import Customer, Order, OrderItem
from .services import cancel_order

admin.site.register(Customer)
admin.site.register(OrderItem)
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
class StockStatusFilter(admin.SimpleListFilter):
    title = "Stock status"
    parameter_name = "stock_status"

    def lookups(self, request, model_admin):
        return [
            ("in_stock", "In stock"),
            ("low_stock", "Low stock"),
            ("out_of_stock", "Out of stock"),
        ]

    def queryset(self, request, queryset):
        if self.value() == "in_stock":
            return queryset.filter(stock_quantity__gt=5)
        if self.value() == "low_stock":
            return queryset.filter(
                stock_quantity__gt=0,
                stock_quantity__lte=5,
            )
        if self.value() == "out_of_stock":
            return queryset.filter(stock_quantity=0)



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "material",
        "price",
        "stock_quantity",
        "stock_status",
        "is_new_arrival",
        "is_active",
    )

    list_filter = (
    "category",
    "material",
    "is_new_arrival",
    "is_active",
    StockStatusFilter,
   )

    search_fields = ("name", "sku")

    list_editable = (
        "price",
        "stock_quantity",
        "is_new_arrival",
        "is_active",
    )

    inlines = [ProductImageInline]
    def stock_status(self, obj):
        if obj.stock_quantity == 0:
            return "Out of stock"
        elif obj.stock_quantity <= 5:
            return "Low stock"
        return "In stock"

    stock_status.short_description = "Stock Status"

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("product", "alt_text", "sort_order")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False

    fields = (
        "product_name",
        "product_sku",
        "quantity",
        "price_at_purchase",
        "subtotal",
    )

    readonly_fields = fields

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer",
        "status",
        "payment_method",
        "payment_status",
        "total_amount",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    )

    search_fields = (
        "order_number",
        "customer__name",
        "customer__phone",
    )

    readonly_fields = (
        "order_number",
        "customer",
        "subtotal",
        "shipping_charge",
        "total_amount",
        "stock_restored",
        "created_at",
        "updated_at",
    )

    date_hierarchy = "created_at"
    inlines = [OrderItemInline]
    actions = ["cancel_selected_orders"]

    

    @admin.action(description="Cancel selected orders and restore stock")
    def cancel_selected_orders(self, request, queryset):
        cancelled_count = 0
        skipped_count = 0

        for order in queryset:
            try:
                result = cancel_order(order.id)

                if result:
                    cancelled_count += 1
                else:
                    skipped_count += 1

            except ValueError as error:
                skipped_count += 1
                self.message_user(
                    request,
                    f"Order {order.order_number}: {error}",
                    level="ERROR",
                )

        if cancelled_count:
            self.message_user(
                request,
                f"{cancelled_count} order(s) cancelled and stock restored.",
            )

        if skipped_count:
            self.message_user(
                request,
                f"{skipped_count} order(s) skipped. Check the errors above.",
                level="WARNING",
            )

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "phone",
        "subject",
        "product",
        "status",
        "created_at",
    )

    list_filter = (
        "subject",
        "status",
        "created_at",
    )

    search_fields = (
        "name",
        "phone",
        "email",
        "message",
    )

    list_editable = ("status",)
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"