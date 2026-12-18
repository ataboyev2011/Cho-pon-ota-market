
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=100,
        label="Ismingiz"
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'password1', 'password2']


class CheckoutForm(forms.Form):
    customer_name = forms.CharField(
        max_length=150,
        label="Ism va familiya"
    )
    phone = forms.CharField(
        max_length=20,
        label="Telefon raqam"
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3}),
        label="Manzil"
    )
