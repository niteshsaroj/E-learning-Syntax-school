from django import forms

class UsernameForm(forms.Form):
    username = forms.CharField(
        max_length=100,
        label="Enter Your Name",
        widget=forms.TextInput(attrs={"class": "form-input"})
    )
