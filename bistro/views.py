from django.shortcuts import get_object_or_404, redirect, render

from bistro.forms import OrderForm
from bistro.models import Dish, Order, Restaurant


def index(request):
    restaurants = Restaurant.objects.select_related("area").all()
    return render(request, "bistro/index.html", {"restaurants": restaurants})


def restaurant_list(request):
    restaurants = Restaurant.objects.select_related("area__country", "area__city").all()
    return render(request, "bistro/restaurant_list.html", {"restaurants": restaurants})


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(
        Restaurant.objects.select_related("area__country", "area__city"), pk=pk
    )
    dishes = restaurant.dishes.all()
    return render(
        request,
        "bistro/restaurant_detail.html",
        {"restaurant": restaurant, "dishes": dishes},
    )


def dish_list(request):
    dishes = Dish.objects.select_related("restaurant").all()
    return render(request, "bistro/dish_list.html", {"dishes": dishes})


def dish_detail(request, pk):
    dish = get_object_or_404(Dish.objects.select_related("restaurant"), pk=pk)
    return render(request, "bistro/dish_detail.html", {"dish": dish})


def order_list(request):
    orders = Order.objects.prefetch_related("dishes").select_related("restaurant").all()
    return render(request, "bistro/order_list.html", {"orders": orders})


def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related("dishes").select_related("restaurant"), pk=pk
    )
    return render(request, "bistro/order_detail.html", {"order": order})


def order_create(request):
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save()
            return redirect("order_detail", pk=order.pk)
    else:
        form = OrderForm()
    return render(request, "bistro/order_form.html", {"form": form})
