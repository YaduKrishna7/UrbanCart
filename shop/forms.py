from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from .models import Customer

# Customer registration form
class RegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=50,required=True)
    last_name = forms.CharField(max_length=49,required=True)
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=15,required=False)
    address = forms.CharField(required=False,widget=forms.Textarea(attrs={'rows': 3}))

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'username',
            'email',
            'phone_number',
            'address',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")

        if Customer.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered as a customer.")
        return email

# Customer login form
class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Enter your username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'}))

# Customer profile update form
class CustomerProfileForm(forms.ModelForm):

    class Meta:
        model = Customer

        fields = [
            'name',
            'email',
            'phone_number',
            'address'
        ]

        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Enter your full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter your email'}),
            'phone_number': forms.TextInput(attrs={'placeholder': 'Enter phone number'}),
            'address': forms.Textarea(attrs={'placeholder': 'Enter your address','rows': 3})}

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        customers = Customer.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)

        if customers.exists():
            raise forms.ValidationError("This email is already in use.")

        users = User.objects.filter(email__iexact=email).exclude(pk=self.instance.user_id)
        if users.exists():
            raise forms.ValidationError("This email belongs to another account.")
        return email