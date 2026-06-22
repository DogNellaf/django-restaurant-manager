from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Language(models.Model):
    title = models.CharField(verbose_name="Название", max_length=50)

    class Meta:
        verbose_name = "Язык"
        verbose_name_plural = "Языки"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Country(models.Model):
    title = models.CharField(verbose_name="Название", max_length=100)

    class Meta:
        verbose_name = "Страна"
        verbose_name_plural = "Страны"
        ordering = ["title"]

    def __str__(self):
        return self.title


class City(models.Model):
    title = models.CharField(verbose_name="Название", max_length=100)

    class Meta:
        verbose_name = "Город"
        verbose_name_plural = "Города"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Area(models.Model):
    country = models.ForeignKey(
        to=Country,
        verbose_name="Страна",
        on_delete=models.CASCADE,
        related_name="areas",
    )
    city = models.ForeignKey(
        to=City,
        verbose_name="Город",
        on_delete=models.CASCADE,
        related_name="areas",
    )

    class Meta:
        verbose_name = "Регион"
        verbose_name_plural = "Регионы"

    def __str__(self):
        return f"{self.country.title} — {self.city.title}"


class Restaurant(models.Model):
    title = models.CharField(verbose_name="Название", max_length=100)
    area = models.ForeignKey(
        to=Area,
        verbose_name="Регион",
        on_delete=models.CASCADE,
        related_name="restaurants",
    )
    address = models.CharField(verbose_name="Адрес", max_length=200)

    class Meta:
        verbose_name = "Ресторан"
        verbose_name_plural = "Рестораны"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Dish(models.Model):
    title = models.CharField(verbose_name="Название", max_length=100)
    image = models.ImageField(
        verbose_name="Изображение",
        upload_to="dishes",
        blank=True,
    )
    description = models.TextField(verbose_name="Описание", blank=True)
    price = models.DecimalField(
        verbose_name="Цена",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    restaurant = models.ForeignKey(
        to=Restaurant,
        verbose_name="Ресторан",
        on_delete=models.CASCADE,
        related_name="dishes",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Order(models.Model):
    created_at = models.DateTimeField(
        verbose_name="Дата и время создания",
        auto_now_add=True,
    )
    dishes = models.ManyToManyField(
        to=Dish,
        verbose_name="Блюда",
        related_name="orders",
    )
    restaurant = models.ForeignKey(
        to=Restaurant,
        verbose_name="Ресторан",
        on_delete=models.SET_NULL,
        related_name="orders",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ #{self.pk} от {self.created_at:%d.%m.%Y %H:%M}"

    @property
    def total_price(self):
        return sum(dish.price for dish in self.dishes.all())
