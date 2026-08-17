from django import forms

from .models import Habit


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["name", "description", "color"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "field-input", "placeholder": "e.g. Read 10 pages", "maxlength": 80}
            ),
            "description": forms.TextInput(
                attrs={"class": "field-input", "placeholder": "Optional note (why it matters)"}
            ),
            "color": forms.RadioSelect(),
        }
