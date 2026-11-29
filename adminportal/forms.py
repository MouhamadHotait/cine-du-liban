from django import forms

from core.models import Film


class FilmForm(forms.ModelForm):
    class Meta:
        model = Film
        fields = [
            "title", "title_arabic", "title_french",
            "description", "description_arabic", "description_french",
            "genre", "duration", "age_rating", "language",
            "status", "release_date", "poster",
        ]
        labels = {
            "title": "Title (English)",
            "title_arabic": "Title (Arabic)",
            "title_french": "Title (French)",
            "description": "Description (English)",
            "description_arabic": "Description (Arabic)",
            "description_french": "Description (French)",
            "duration": "Duration (minutes)",
            "poster": "Poster image link (URL)",
        }
        widgets = {
            "release_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "description_arabic": forms.Textarea(attrs={"rows": 3, "dir": "rtl"}),
            "description_french": forms.Textarea(attrs={"rows": 3}),
            "title_arabic": forms.TextInput(attrs={"dir": "rtl"}),
        }
from core.models import Poll


class PollForm(forms.ModelForm):
    films = forms.ModelMultipleChoiceField(
        queryset=Film.objects.order_by("title"),
        widget=forms.CheckboxSelectMultiple,
        label="Film options (choose 2 to 5)",
    )

    class Meta:
        model = Poll
        fields = ["question", "question_arabic", "question_french"]
        labels = {
            "question": "Question (English)",
            "question_arabic": "Question (Arabic)",
            "question_french": "Question (French)",
        }
        widgets = {"question_arabic": forms.TextInput(attrs={"dir": "rtl"})}

    def clean_films(self):
        films = self.cleaned_data["films"]
        if not 2 <= len(films) <= 5:
            raise forms.ValidationError("A poll needs between 2 and 5 film options.")
        return films