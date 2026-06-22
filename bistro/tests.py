from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from bistro.forms import OrderForm
from bistro.models import Area, City, Country, Dish, Language, Order, Restaurant


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_country(title="Россия"):
    return Country.objects.create(title=title)


def make_city(title="Москва"):
    return City.objects.create(title=title)


def make_area(country=None, city=None):
    return Area.objects.create(
        country=country or make_country(),
        city=city or make_city(),
    )


def make_restaurant(title="Тестовый ресторан", address="ул. Тестовая, 1", area=None):
    return Restaurant.objects.create(
        title=title,
        address=address,
        area=area or make_area(),
    )


def make_dish(title="Тестовое блюдо", price="250.00", restaurant=None, description="Описание"):
    return Dish.objects.create(
        title=title,
        price=Decimal(price),
        description=description,
        restaurant=restaurant or make_restaurant(),
    )


def make_order(restaurant=None, dishes=None):
    order = Order.objects.create(restaurant=restaurant or make_restaurant())
    if dishes:
        order.dishes.set(dishes)
    return order


# ---------------------------------------------------------------------------
# Model: Language
# ---------------------------------------------------------------------------

class LanguageModelTest(TestCase):
    def test_str(self):
        lang = Language.objects.create(title="Русский")
        self.assertEqual(str(lang), "Русский")

    def test_ordering(self):
        Language.objects.create(title="Японский")
        Language.objects.create(title="Английский")
        titles = list(Language.objects.values_list("title", flat=True))
        self.assertEqual(titles, sorted(titles))


# ---------------------------------------------------------------------------
# Model: Country
# ---------------------------------------------------------------------------

class CountryModelTest(TestCase):
    def test_str(self):
        country = make_country("Россия")
        self.assertEqual(str(country), "Россия")

    def test_ordering(self):
        make_country("Япония")
        make_country("Германия")
        titles = list(Country.objects.values_list("title", flat=True))
        self.assertEqual(titles, sorted(titles))


# ---------------------------------------------------------------------------
# Model: City
# ---------------------------------------------------------------------------

class CityModelTest(TestCase):
    def test_str(self):
        city = make_city("Москва")
        self.assertEqual(str(city), "Москва")

    def test_ordering(self):
        make_city("Ярославль")
        make_city("Брянск")
        titles = list(City.objects.values_list("title", flat=True))
        self.assertEqual(titles, sorted(titles))


# ---------------------------------------------------------------------------
# Model: Area
# ---------------------------------------------------------------------------

class AreaModelTest(TestCase):
    def test_str(self):
        country = make_country("Россия")
        city = make_city("Москва")
        area = Area.objects.create(country=country, city=city)
        self.assertEqual(str(area), "Россия — Москва")

    def test_cascade_delete_country(self):
        country = make_country()
        city = make_city()
        area = Area.objects.create(country=country, city=city)
        country.delete()
        self.assertFalse(Area.objects.filter(pk=area.pk).exists())

    def test_cascade_delete_city(self):
        country = make_country()
        city = make_city()
        area = Area.objects.create(country=country, city=city)
        city.delete()
        self.assertFalse(Area.objects.filter(pk=area.pk).exists())

    def test_related_name(self):
        area = make_area()
        self.assertIn(area, area.country.areas.all())
        self.assertIn(area, area.city.areas.all())


# ---------------------------------------------------------------------------
# Model: Restaurant
# ---------------------------------------------------------------------------

class RestaurantModelTest(TestCase):
    def test_str(self):
        restaurant = make_restaurant("Пицца Лето")
        self.assertEqual(str(restaurant), "Пицца Лето")

    def test_fields(self):
        area = make_area()
        restaurant = Restaurant.objects.create(
            title="Суши Мира", area=area, address="пр. Мира, 10"
        )
        self.assertEqual(restaurant.title, "Суши Мира")
        self.assertEqual(restaurant.address, "пр. Мира, 10")
        self.assertEqual(restaurant.area, area)

    def test_ordering(self):
        make_restaurant("Якитория")
        make_restaurant("Бургер Кинг")
        titles = list(Restaurant.objects.values_list("title", flat=True))
        self.assertEqual(titles, sorted(titles))

    def test_cascade_delete_area(self):
        area = make_area()
        restaurant = make_restaurant(area=area)
        area.delete()
        self.assertFalse(Restaurant.objects.filter(pk=restaurant.pk).exists())

    def test_related_name(self):
        area = make_area()
        restaurant = make_restaurant(area=area)
        self.assertIn(restaurant, area.restaurants.all())


# ---------------------------------------------------------------------------
# Model: Dish
# ---------------------------------------------------------------------------

class DishModelTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()

    def test_str(self):
        dish = make_dish("Борщ", restaurant=self.restaurant)
        self.assertEqual(str(dish), "Борщ")

    def test_valid_price(self):
        dish = make_dish(price="199.99", restaurant=self.restaurant)
        self.assertEqual(dish.price, Decimal("199.99"))

    def test_price_zero_invalid(self):
        dish = Dish(title="Блюдо", price=Decimal("0.00"), restaurant=self.restaurant)
        with self.assertRaises(ValidationError):
            dish.full_clean()

    def test_price_negative_invalid(self):
        dish = Dish(title="Блюдо", price=Decimal("-10.00"), restaurant=self.restaurant)
        with self.assertRaises(ValidationError):
            dish.full_clean()

    def test_price_minimum_valid(self):
        dish = make_dish(price="0.01", restaurant=self.restaurant)
        self.assertEqual(dish.price, Decimal("0.01"))

    def test_restaurant_relation(self):
        dish = make_dish(restaurant=self.restaurant)
        self.assertEqual(dish.restaurant, self.restaurant)
        self.assertIn(dish, self.restaurant.dishes.all())

    def test_restaurant_optional(self):
        dish = Dish.objects.create(title="Блюдо без ресторана", price=Decimal("100.00"))
        self.assertIsNone(dish.restaurant)

    def test_ordering(self):
        make_dish("Яблочный пирог", restaurant=self.restaurant)
        make_dish("Борщ", restaurant=self.restaurant)
        titles = list(Dish.objects.values_list("title", flat=True))
        self.assertEqual(titles, sorted(titles))

    def test_cascade_delete_restaurant(self):
        restaurant = make_restaurant()
        dish = make_dish(restaurant=restaurant)
        restaurant.delete()
        self.assertFalse(Dish.objects.filter(pk=dish.pk).exists())


# ---------------------------------------------------------------------------
# Model: Order
# ---------------------------------------------------------------------------

class OrderModelTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()
        self.dish1 = make_dish("Суп", price="150.00", restaurant=self.restaurant)
        self.dish2 = make_dish("Салат", price="120.00", restaurant=self.restaurant)

    def test_str_contains_pk(self):
        order = make_order(self.restaurant, [self.dish1])
        self.assertIn(str(order.pk), str(order))

    def test_total_price(self):
        order = make_order(self.restaurant, [self.dish1, self.dish2])
        self.assertEqual(order.total_price, Decimal("270.00"))

    def test_total_price_single_dish(self):
        order = make_order(self.restaurant, [self.dish1])
        self.assertEqual(order.total_price, Decimal("150.00"))

    def test_total_price_empty(self):
        order = make_order(self.restaurant)
        self.assertEqual(order.total_price, 0)

    def test_created_at_auto(self):
        order = make_order(self.restaurant, [self.dish1])
        self.assertIsNotNone(order.created_at)

    def test_ordering_newest_first(self):
        order1 = make_order(self.restaurant, [self.dish1])
        order2 = make_order(self.restaurant, [self.dish2])
        orders = list(Order.objects.values_list("pk", flat=True))
        self.assertEqual(orders[0], order2.pk)

    def test_restaurant_optional(self):
        order = Order.objects.create()
        order.dishes.set([self.dish1])
        self.assertIsNone(order.restaurant)

    def test_restaurant_set_null_on_delete(self):
        restaurant = make_restaurant("Temp")
        order = make_order(restaurant, [self.dish1])
        restaurant.delete()
        order.refresh_from_db()
        self.assertIsNone(order.restaurant)

    def test_dishes_related_name(self):
        order = make_order(self.restaurant, [self.dish1])
        self.assertIn(order, self.dish1.orders.all())


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------

class IndexViewTest(TestCase):
    def test_status_ok(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("index"))
        self.assertTemplateUsed(response, "bistro/index.html")

    def test_context_has_restaurants(self):
        make_restaurant("Ресторан А")
        make_restaurant("Ресторан Б")
        response = self.client.get(reverse("index"))
        self.assertIn("restaurants", response.context)
        self.assertEqual(len(response.context["restaurants"]), 2)

    def test_context_empty(self):
        response = self.client.get(reverse("index"))
        self.assertQuerySetEqual(response.context["restaurants"], [])


class RestaurantListViewTest(TestCase):
    def test_status_ok(self):
        response = self.client.get(reverse("restaurant_list"))
        self.assertEqual(response.status_code, 200)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("restaurant_list"))
        self.assertTemplateUsed(response, "bistro/restaurant_list.html")

    def test_shows_all_restaurants(self):
        make_restaurant("Первый")
        make_restaurant("Второй")
        response = self.client.get(reverse("restaurant_list"))
        self.assertEqual(len(response.context["restaurants"]), 2)


class RestaurantDetailViewTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()
        self.dish = make_dish(restaurant=self.restaurant)

    def test_status_ok(self):
        response = self.client.get(reverse("restaurant_detail", args=[self.restaurant.pk]))
        self.assertEqual(response.status_code, 200)

    def test_404_for_missing(self):
        response = self.client.get(reverse("restaurant_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_context_restaurant(self):
        response = self.client.get(reverse("restaurant_detail", args=[self.restaurant.pk]))
        self.assertEqual(response.context["restaurant"], self.restaurant)

    def test_context_dishes(self):
        response = self.client.get(reverse("restaurant_detail", args=[self.restaurant.pk]))
        self.assertIn(self.dish, response.context["dishes"])

    def test_uses_correct_template(self):
        response = self.client.get(reverse("restaurant_detail", args=[self.restaurant.pk]))
        self.assertTemplateUsed(response, "bistro/restaurant_detail.html")


class DishListViewTest(TestCase):
    def test_status_ok(self):
        response = self.client.get(reverse("dish_list"))
        self.assertEqual(response.status_code, 200)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("dish_list"))
        self.assertTemplateUsed(response, "bistro/dish_list.html")

    def test_shows_all_dishes(self):
        make_dish("Борщ")
        make_dish("Пельмени")
        response = self.client.get(reverse("dish_list"))
        self.assertEqual(len(response.context["dishes"]), 2)


class DishDetailViewTest(TestCase):
    def setUp(self):
        self.dish = make_dish()

    def test_status_ok(self):
        response = self.client.get(reverse("dish_detail", args=[self.dish.pk]))
        self.assertEqual(response.status_code, 200)

    def test_404_for_missing(self):
        response = self.client.get(reverse("dish_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_context_dish(self):
        response = self.client.get(reverse("dish_detail", args=[self.dish.pk]))
        self.assertEqual(response.context["dish"], self.dish)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("dish_detail", args=[self.dish.pk]))
        self.assertTemplateUsed(response, "bistro/dish_detail.html")


class OrderListViewTest(TestCase):
    def test_status_ok(self):
        response = self.client.get(reverse("order_list"))
        self.assertEqual(response.status_code, 200)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("order_list"))
        self.assertTemplateUsed(response, "bistro/order_list.html")

    def test_shows_all_orders(self):
        restaurant = make_restaurant()
        dish = make_dish(restaurant=restaurant)
        make_order(restaurant, [dish])
        make_order(restaurant, [dish])
        response = self.client.get(reverse("order_list"))
        self.assertEqual(len(response.context["orders"]), 2)


class OrderDetailViewTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()
        self.dish = make_dish(restaurant=self.restaurant)
        self.order = make_order(self.restaurant, [self.dish])

    def test_status_ok(self):
        response = self.client.get(reverse("order_detail", args=[self.order.pk]))
        self.assertEqual(response.status_code, 200)

    def test_404_for_missing(self):
        response = self.client.get(reverse("order_detail", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_context_order(self):
        response = self.client.get(reverse("order_detail", args=[self.order.pk]))
        self.assertEqual(response.context["order"], self.order)

    def test_uses_correct_template(self):
        response = self.client.get(reverse("order_detail", args=[self.order.pk]))
        self.assertTemplateUsed(response, "bistro/order_detail.html")


class OrderCreateViewTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()
        self.dish = make_dish(restaurant=self.restaurant)

    def test_get_status_ok(self):
        response = self.client.get(reverse("order_create"))
        self.assertEqual(response.status_code, 200)

    def test_get_uses_correct_template(self):
        response = self.client.get(reverse("order_create"))
        self.assertTemplateUsed(response, "bistro/order_form.html")

    def test_post_valid_creates_order(self):
        self.client.post(
            reverse("order_create"),
            {"restaurant": self.restaurant.pk, "dishes": [self.dish.pk]},
        )
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertIn(self.dish, order.dishes.all())

    def test_post_valid_redirects_to_detail(self):
        response = self.client.post(
            reverse("order_create"),
            {"restaurant": self.restaurant.pk, "dishes": [self.dish.pk]},
        )
        order = Order.objects.first()
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))

    def test_post_no_dishes_invalid(self):
        response = self.client.post(
            reverse("order_create"),
            {"restaurant": self.restaurant.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertIn("dishes", response.context["form"].errors)

    def test_post_without_restaurant_valid(self):
        self.client.post(
            reverse("order_create"),
            {"dishes": [self.dish.pk]},
        )
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertIsNone(order.restaurant)


# ---------------------------------------------------------------------------
# Forms
# ---------------------------------------------------------------------------

class OrderFormTest(TestCase):
    def setUp(self):
        self.restaurant = make_restaurant()
        self.dish = make_dish(restaurant=self.restaurant)

    def test_valid_with_restaurant_and_dishes(self):
        form = OrderForm(data={"restaurant": self.restaurant.pk, "dishes": [self.dish.pk]})
        self.assertTrue(form.is_valid(), form.errors)

    def test_valid_without_restaurant(self):
        form = OrderForm(data={"dishes": [self.dish.pk]})
        self.assertTrue(form.is_valid(), form.errors)

    def test_invalid_without_dishes(self):
        form = OrderForm(data={"restaurant": self.restaurant.pk})
        self.assertFalse(form.is_valid())
        self.assertIn("dishes", form.errors)

    def test_invalid_empty(self):
        form = OrderForm(data={})
        self.assertFalse(form.is_valid())

    def test_saves_correctly(self):
        form = OrderForm(data={"restaurant": self.restaurant.pk, "dishes": [self.dish.pk]})
        self.assertTrue(form.is_valid())
        order = form.save()
        self.assertEqual(order.restaurant, self.restaurant)
        self.assertIn(self.dish, order.dishes.all())
