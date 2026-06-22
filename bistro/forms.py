from django import forms

from bistro.models import Dish, Order


class OrderForm(forms.ModelForm):
    dishes = forms.ModelMultipleChoiceField(
        queryset=Dish.objects.select_related("restaurant").all(),
        widget=forms.CheckboxSelectMultiple,
        label="Блюда",
        required=True,
    )

    class Meta:
        model = Order
        fields = ["restaurant", "dishes"]
        labels = {
            "restaurant": "Ресторан",
        }

    def clean_dishes(self):
        dishes = self.cleaned_data.get("dishes")
        if not dishes:
            raise forms.ValidationError("Выберите хотя бы одно блюдо.")
        return dishes
