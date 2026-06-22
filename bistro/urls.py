from django.urls import path

from bistro import views

urlpatterns = [
    path("", views.index, name="index"),
    path("restaurants/", views.restaurant_list, name="restaurant_list"),
    path("restaurants/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("dishes/", views.dish_list, name="dish_list"),
    path("dishes/<int:pk>/", views.dish_detail, name="dish_detail"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/new/", views.order_create, name="order_create"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
]
