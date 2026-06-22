from decimal import Decimal

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("bistro", "0007_alter_dish_image"),
    ]

    operations = [
        # Expand CharField max_lengths
        migrations.AlterField(
            model_name="language",
            name="title",
            field=models.CharField(max_length=50, verbose_name="РќР°Р·РІР°РЅРёРµ"),
        ),
        migrations.AlterField(
            model_name="country",
            name="title",
            field=models.CharField(max_length=100, verbose_name="РќР°Р·РІР°РЅРёРµ"),
        ),
        migrations.AlterField(
            model_name="city",
            name="title",
            field=models.CharField(max_length=100, verbose_name="РќР°Р·РІР°РЅРёРµ"),
        ),
        migrations.AlterField(
            model_name="restaurant",
            name="title",
            field=models.CharField(max_length=100, verbose_name="РќР°Р·РІР°РЅРёРµ"),
        ),
        migrations.AlterField(
            model_name="restaurant",
            name="address",
            field=models.CharField(max_length=200, verbose_name="РђРґСЂРµСЃ"),
        ),
        migrations.AlterField(
            model_name="dish",
            name="title",
            field=models.CharField(max_length=100, verbose_name="РќР°Р·РІР°РЅРёРµ"),
        ),
        # Dish: image в†’ ImageField with blank=True
        migrations.AlterField(
            model_name="dish",
            name="image",
            field=models.ImageField(blank=True, upload_to="dishes", verbose_name="РР·РѕР±СЂР°Р¶РµРЅРёРµ"),
        ),
        # Dish: description в†’ allow blank
        migrations.AlterField(
            model_name="dish",
            name="description",
            field=models.TextField(blank=True, verbose_name="РћРїРёСЃР°РЅРёРµ"),
        ),
        # Dish: FloatField в†’ DecimalField with MinValueValidator
        migrations.AlterField(
            model_name="dish",
            name="price",
            field=models.DecimalField(
                decimal_places=2,
                max_digits=8,
                validators=[django.core.validators.MinValueValidator(Decimal("0.01"))],
                verbose_name="Р¦РµРЅР°",
            ),
        ),
        # Add restaurant FK to Dish
        migrations.AddField(
            model_name="dish",
            name="restaurant",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="dishes",
                to="bistro.restaurant",
                verbose_name="Р РµСЃС‚РѕСЂР°РЅ",
            ),
        ),
        # Add related_names to FK fields
        migrations.AlterField(
            model_name="area",
            name="country",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="areas",
                to="bistro.country",
                verbose_name="РЎС‚СЂР°РЅР°",
            ),
        ),
        migrations.AlterField(
            model_name="area",
            name="city",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="areas",
                to="bistro.city",
                verbose_name="Р“РѕСЂРѕРґ",
            ),
        ),
        migrations.AlterField(
            model_name="restaurant",
            name="area",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="restaurants",
                to="bistro.area",
                verbose_name="Р РµРіРёРѕРЅ",
            ),
        ),
        # Order: auto_now в†’ auto_now_add
        migrations.AlterField(
            model_name="order",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True, verbose_name="Р”Р°С‚Р° Рё РІСЂРµРјСЏ СЃРѕР·РґР°РЅРёСЏ"),
        ),
        # Order: rename dish в†’ dishes
        migrations.RenameField(
            model_name="order",
            old_name="dish",
            new_name="dishes",
        ),
        # Order: update dishes M2M to have related_name
        migrations.AlterField(
            model_name="order",
            name="dishes",
            field=models.ManyToManyField(
                related_name="orders",
                to="bistro.dish",
                verbose_name="Р‘Р»СЋРґР°",
            ),
        ),
        # Add restaurant FK to Order
        migrations.AddField(
            model_name="order",
            name="restaurant",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="orders",
                to="bistro.restaurant",
                verbose_name="Р РµСЃС‚РѕСЂР°РЅ",
            ),
        ),
        # Add ordering to models
        migrations.AlterModelOptions(
            name="language",
            options={"ordering": ["title"], "verbose_name": "РЇР·С‹Рє", "verbose_name_plural": "РЇР·С‹РєРё"},
        ),
        migrations.AlterModelOptions(
            name="country",
            options={"ordering": ["title"], "verbose_name": "РЎС‚СЂР°РЅР°", "verbose_name_plural": "РЎС‚СЂР°РЅС‹"},
        ),
        migrations.AlterModelOptions(
            name="city",
            options={"ordering": ["title"], "verbose_name": "Р“РѕСЂРѕРґ", "verbose_name_plural": "Р“РѕСЂРѕРґР°"},
        ),
        migrations.AlterModelOptions(
            name="dish",
            options={"ordering": ["title"], "verbose_name": "Р‘Р»СЋРґРѕ", "verbose_name_plural": "Р‘Р»СЋРґР°"},
        ),
        migrations.AlterModelOptions(
            name="restaurant",
            options={"ordering": ["title"], "verbose_name": "Р РµСЃС‚РѕСЂР°РЅ", "verbose_name_plural": "Р РµСЃС‚РѕСЂР°РЅС‹"},
        ),
        migrations.AlterModelOptions(
            name="order",
            options={"ordering": ["-created_at"], "verbose_name": "Р—Р°РєР°Р·", "verbose_name_plural": "Р—Р°РєР°Р·С‹"},
        ),
    ]

