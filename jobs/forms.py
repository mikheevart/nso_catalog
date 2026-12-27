from django import forms
from .models import Vacancy

class PublicVacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = [
            "title", "settlement", "employer_name", "employment_type",
            "salary_from", "salary_to", "salary_comment",
            "schedule", "address", "phone", "contact_person", "description"
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Например: Продавец-кассир или Разнорабочий на смену"}),
            "settlement": forms.Select(attrs={"class": "uk-select"}),
            "employer_name": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Название компании или «Частное лицо»"}),
            "employment_type": forms.Select(attrs={"class": "uk-select"}),
            "salary_from": forms.NumberInput(attrs={"class": "uk-input", "placeholder": "От"}),
            "salary_to": forms.NumberInput(attrs={"class": "uk-input", "placeholder": "До"}),
            "salary_comment": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Например: за смену / на руки"}),
            "schedule": forms.TextInput(attrs={"class": "uk-input", "placeholder": "2/2, 5/2 или разовый выход"}),
            "address": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Адрес места работы"}),
            "phone": forms.TextInput(attrs={"class": "uk-input", "placeholder": "+7 (999) 000-00-00"}),
            "contact_person": forms.TextInput(attrs={"class": "uk-input", "placeholder": "Имя контактного лица"}),
            "description": forms.Textarea(attrs={"class": "uk-textarea", "rows": 5, "placeholder": "Обязанности, требования и условия оплаты"}),
        }
