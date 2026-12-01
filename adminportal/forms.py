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
# ---------- Staff accounts (FRA6, FRA7) – Ibrahim ----------

from core.models import Staff


class StaffForm(forms.ModelForm):
    new_password = forms.CharField(
        label="Password", required=False, widget=forms.PasswordInput,
        help_text="Required for a new account. Leave empty to keep the current password.",
    )

    class Meta:
        model = Staff
        fields = ["name", "phone", "email", "username", "role", "active"]
        labels = {"active": "Account active (can log in)"}

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get("new_password", "")
        if not self.instance.pk and not password:
            self.add_error("new_password", "A new account needs a password.")
        if password and len(password) < 8:
            self.add_error("new_password", "Use at least 8 characters.")
        return cleaned