from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path(
        "category/<slug:slug>/",
        views.category_products,
        name="category_products"
    ),
    path(
        "product/<int:pk>/",
        views.product_detail,
        name="product_detail"
    ),

     path(
        "cart/",
        views.cart_detail,
        name="cart_detail"
    ),

    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),
    path(
    "api/checkout/",
    views.checkout_api,
    name="checkout_api"
    ),

    path(
    "checkout/",
    views.checkout_page,
    name="checkout_page"
    ),

    path(
    "order-success/<uuid:order_number>/",
    views.order_success,
    name="order_success"
    ),


    path(
    "cart/update/<int:product_id>/",
    views.update_cart,
    name="update_cart"
    ),

    path(
    "cart/remove/<int:product_id>/",
    views.remove_from_cart,
    name="remove_from_cart"
    ),

    path("api/categories/", views.category_api, name="category_api"),
    path("api/products/", views.product_api, name="product_api"),
    path("api/products/<int:pk>/", views.product_detail_api, name="product_detail_api"),
    path("api/cart/", views.cart_api, name="cart_api"),
path("api/cart/add/", views.cart_add_api, name="cart_add_api"),
path("api/cart/update/<int:product_id>/", views.cart_update_api, name="cart_update_api"),
path("api/cart/remove/<int:product_id>/", views.cart_remove_api, name="cart_remove_api"),
path("api/enquiries/", views.enquiry_api, name="enquiry_api"),
]