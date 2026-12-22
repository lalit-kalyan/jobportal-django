from django.shortcuts import redirect, render
from .forms import RegistrationForm
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.views.generic import FormView 
from django.contrib import messages
from .forms import EmailLoginForm



# Create your views here.
class RegisterView(FormView):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('/')  # Redirect to home if already logged in
        return super().dispatch(request, *args, **kwargs)
    form_class = RegistrationForm
    template_name = 'accounts/register.html'
    success_url ='/auth/login/'
    
    def form_valid(self, form):
        user = form.save()
        # hash the password
        user.set_password(form.cleaned_data['password'])
        user.save()
        messages.success(
            self.request,
            'Registration successful! You can now log in.'  # Or customize
        )
        return redirect('login')
    
    def form_invalid(self, form):
        # Optional: Handle errors with messages
        messages.error(self.request, 'Please correct the errors below.')
        return super().form_invalid(form)
        
def login_view(request):
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('/')  # Redirect to home if already logged in
        return super().dispatch(request, *args, **kwargs)
    
    
    
    if request.method == 'POST':
        form = EmailLoginForm(request, data=request.POST)
        print("---------------------------------------------")
        print(form)
        print("---------------------------------------------")
        print(form.is_valid())
        if form.is_valid():
            user = form.get_user()
            print(user)
            login(request, user)
            return redirect('/')
    else:
        form = EmailLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


# Optional: Logout view (add if needed)
@login_required
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')


# forget password view ----------------------------------------
class PasswordResetView(FormView):
    pass

# change password view ----------------------------------------
class PasswordChangeView(FormView):
    pass