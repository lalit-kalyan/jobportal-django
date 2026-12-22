from  django import forms
from .models import CustomUser
from django.forms.widgets import TextInput, EmailInput
from django.contrib.auth.forms import AuthenticationForm

class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(
        attrs={
            'class': 'form-control auth-input',
            'placeholder': 'Enter password'
        }),
        help_text='Password must be at least 6 characters long.'
        )
    
    
    confirm_password = forms.CharField(widget=forms.PasswordInput(
        attrs={
            'class': 'form-control auth-input',
            'placeholder': 'Confirm password'
        }
    ),
        help_text='Enter the same password as above for verification.'
    )
    
    class Meta:
        model = CustomUser
        fields = ['name', 'email', 'password', 'confirm_password']
        labels = {
            'name': 'Name',
            'email': 'Email Address',
            'class_name': 'Standerd',
            'password': 'Password',
            'confirm_password': 'Confirm Password',
        }
        widgets = {
            'name': TextInput(attrs={
                'placeholder': 'Enter your full name',
                'class': 'form-control auth-input'
            }),
            'email': EmailInput(attrs={
                'placeholder': 'Enter your email',
                'class': 'form-control auth-input'
            }),
        }
        
        
        
        def clean(self):
            cleaned_data = super().clean()
            password = cleaned_data.get("password")
            confirm_password = cleaned_data.get("confirm_password")
            
            if password != confirm_password:
                raise forms.ValidationError("Passwords do not match...!")
                
            return cleaned_data
        
        def clean_email(self):
            email = self.cleaned_data.get('email')
            if CustomUser.objects.filter(email=email).exists():
                raise forms.ValidationError("A user with this Email already exists")
            return email
        
        
        def save(self, commit=True):
            user = super().save(commit=False)
            user.set_password(self.cleaned_data["password"])
            if commit:
                user.save()
        
        
# class EmailLoginForm(AuthenticationForm):
#     username = forms.EmailField(widget=forms.EmailInput(attrs={'autofocus': True}))
    
    
class EmailLoginForm(AuthenticationForm):
    # 'username' naam rakha hai kyunki AuthenticationForm isko expect karta hai
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control auth-input',
            'placeholder': 'Apna email daalo',
            'autofocus': True
        }),
        label="Email"
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control auth-input',
            'placeholder': 'Password daalo'
        }),
        label="Password"
    )    