from django import forms
from .models import City
from .exceptions import InvalidFieldError

# Набор популярных ISO кодов и названий — можно дополнить
COUNTRIES = [
    ("RU", "Russia (RU)"),
    ("US", "United States (US)"),
    ("GB", "United Kingdom (GB)"),
    ("DE", "Germany (DE)"),
    ("FR", "France (FR)"),
    ("ES", "Spain (ES)"),
    ("IT", "Italy (IT)"),
    ("CN", "China (CN)"),
    ("JP", "Japan (JP)"),
    ("BR", "Brazil (BR)"),
    ("IN", "India (IN)"),
    ("MX", "Mexico (MX)"),
    ("TR", "Turkey (TR)"),
    ("UA", "Ukraine (UA)"),
    ("PL", "Poland (PL)"),
    ("NL", "Netherlands (NL)"),
    ("SE", "Sweden (SE)"),
    ("NO", "Norway (NO)"),
    ("FI", "Finland (FI)"),
    ("CA", "Canada (CA)"),
]

class CityForm(forms.ModelForm):
    """
    Форма для создания/редактирования города.
    Поле name может быть в формате: "Moscow" или "Moscow, RU"
    При наличии кода после запятой — он будет использован как country.
    Также есть отдельный select для страны.
    """
    country = forms.ChoiceField(choices=[("", "— не указывать —")] + COUNTRIES, required=False, label="Страна")

    class Meta:
        model = City
        fields = ['name', 'country']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Название города (можно: "Moscow, RU")', 'style': 'width:100%;'}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError('Название города обязательно.')
        # Если пользователь ввёл "City, XX", распарсим
        if ',' in name:
            parts = [p.strip() for p in name.split(',')]
            if len(parts) >= 2 and len(parts[-1]) <= 3:
                # сохраним сокращение страны в поле country (если не указан отдельно)
                self.cleaned_data['name'] = ','.join(parts[:-1]).strip()
                # оставим country как код в верхнем регистре
                if not self.cleaned_data.get('country'):
                    self.cleaned_data['country'] = parts[-1].upper()
                return self.cleaned_data['name']
        return name
