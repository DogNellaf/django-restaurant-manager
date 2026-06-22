from django.contrib import admin

from bistro.models import Area, City, Country, Dish, Language, Order, Restaurant


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ["title", "restaurant", "price"]
    list_filter = ["restaurant"]
    search_fields = ["title", "description"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["__str__", "restaurant", "created_at", "total_price_display"]
    list_filter = ["restaurant", "created_at"]
    filter_horizontal = ["dishes"]

    @admin.display(description="Сумма")
    def total_price_display(self, obj):
        return f"{obj.total_price} ₽"


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ["title", "area", "address"]
    list_filter = ["area"]
    search_fields = ["title", "address"]


admin.site.register(Country)
admin.site.register(City)
admin.site.register(Area)
admin.site.register(Language)
