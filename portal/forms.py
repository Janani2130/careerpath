from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["full_name", "phone", "college", "degree", "cgpa", "summary", "projects"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs["class"] = "form-control"
        self.fields["summary"].widget.attrs["rows"] = 3
        self.fields["projects"].widget.attrs["rows"] = 4
