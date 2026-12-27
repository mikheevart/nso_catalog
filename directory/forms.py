from django import forms
from .models import Category, Organization, Settlement

class PublicOrganizationForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        label="Рубрики деятельности",
        required=True,
        widget=forms.SelectMultiple(attrs={"class": "uk-select", "size": 5}),
    )

    class Meta:
        model = Organization
        fields = ["name", "settlement", "categories", "address", "phone", "website", "work_hours", "description"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Например: Автосервис «Форсаж»"}),
            "settlement": forms.Select(attrs={"class": "uk-select"}),
            "address": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Улица, номер дома"}),
            "phone": forms.TextInput(attrs={"class": "uk-input", "placeholder": "+7 (999) 000-00-00"}),
            "website": forms.URLInput(attrs={"class": "uk-input", "placeholder": "https://..."}),
            "work_hours": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Пн-Пт 09:00–18:00"}),
            "description": forms.Textarea(attrs={"class": "uk-textarea", "rows": 4, "placeholder": "Кратко опишите услуги и преимущества компании"}),
        }
