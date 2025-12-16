from django.shortcuts import render, redirect, get_object_or_404 
from django.conf import settings 
from django.views import View
from django.utils.translation import activate
from django.utils.translation import get_language
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import EmailMessage
from django.utils import timezone
from django.urls import reverse
from .models import *
import re
from django.contrib.auth import authenticate, login
from allauth.socialaccount.models import SocialAccount
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView, DetailView
from product.models import Product
 
def official(request):
    products = Product.objects.all()[0:10]
    return render(request, 'official.html', {'products': products})

class SignUpView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            request.session['accessed_dashboard'] = False
            return redirect('dashboard')
        return render(request, 'sign-up.html')

    def post(self, request):
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        user_data_has_error = False

        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            user_data_has_error = True
            messages.error(request, "Invalid email format")

        if User.objects.filter(username=username).exists():
            user_data_has_error = True
            messages.error(request, "Username already exists")

        if User.objects.filter(email=email).exists():
            user_data_has_error = True
            messages.error(request, "Email already exists. Please sign in.")

        if len(password) < 9:
            user_data_has_error = True
            messages.error(request, "Password must be at least 9 characters")

        if user_data_has_error:
            return render(request, 'sign-up.html')

        user = User.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            email=email,
            username=username,
            password=password
        )

        messages.success(request, "Account created successfully! Please sign in.")
        return redirect('sign-in')

def social_login_redirect(request, provider):
    if request.user.is_authenticated:
        return redirect('dashboard')

    email = request.GET.get('email')  
    user = User.objects.filter(email=email).first()

    if user:
        messages.info(request, "You already have an account. Please sign in.")
        return redirect('sign-in')

    return redirect(f"/accounts/{provider}/login/")  

class SignInView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            request.session['accessed_dashboard'] = False
            return redirect('dashboard')
        return render(request, 'sign-in.html')

    def post(self, request):
        username_or_email = request.POST.get('username')  
        password = request.POST.get('password')

        if self.is_valid_email(username_or_email):
            user = User.objects.filter(email=username_or_email).first()
            if user:
                username_or_email = user.username  

        user = authenticate(request, username=username_or_email, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            user_exists = User.objects.filter(username=username_or_email).exists() or \
                          User.objects.filter(email=username_or_email).exists()

            if user_exists:
                messages.error(request, "Incorrect password. Please try again.")
            else:
                messages.error(request, "No account found. Please sign up.")
                return redirect('sign-up')  

        return render(request, 'sign-in.html')

    def is_valid_email(self, email):
        validator = EmailValidator()
        try:
            validator(email)
            return True
        except ValidationError:
            return False

class ForgotPasswordView(View):
    def get(self, request):
        return render(request, 'forgot-password.html')

    def post(self, request):
        email = request.POST.get('email')

        try:
            user = User.objects.get(email=email)

            new_password_reset = PasswordReset(user=user)
            new_password_reset.save()

            password_reset_url = request.build_absolute_uri(reverse('reset-password', kwargs={'reset_id': new_password_reset.reset_id}))

            email_body = f'Reset your password using the link below:\n\n{password_reset_url}'

            email_message = EmailMessage(
                'Reset your password',  
                email_body,
                settings.EMAIL_HOST_USER, 
                [email]  
            )
            email_message.fail_silently = False
            email_message.send()

            messages.success(request, "Password reset link has been sent to your email. Can't see it? Try your spam folder or ask us to resend the link.")
            return redirect('password-reset-sent', new_password_reset.reset_id)  

        except User.DoesNotExist:
            messages.error(request, f"No user with email '{email}' found.")
            return redirect('forgot-password')

def password_reset_sent(request, reset_id):
    if PasswordReset.objects.filter(reset_id=reset_id).exists():
        return render(request, 'password-reset-sent.html', {'reset_id': reset_id})

    messages.error(request, _('Invalid reset ID. Please request a new password reset link.'))
    return redirect('forgot-password')

def reset_password(request, reset_id):
    password_reset_id = get_object_or_404(PasswordReset, reset_id=reset_id)

    if request.method == "POST":
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return redirect('reset-password', reset_id=reset_id)


        if len(password) < 9:
            messages.error(request, 'Password must be at least 9 characters long')
            return redirect('reset-password', reset_id=reset_id)

        expiration_time = password_reset_id.created_when + timezone.timedelta(minutes=10)
        if timezone.now() > expiration_time:
            messages.error(request, 'Reset link has expired. Please request a new one.')
            password_reset_id.delete()
            return redirect('forgot-password')

        
        user = password_reset_id.user
        user.set_password(password)
        user.save()

        password_reset_id.delete()

        messages.success(request, 'Password successfully reset. You can now sign in.')
        return redirect('sign-in')

    return render(request, 'reset-password.html', {'reset_id': reset_id})


def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('official')

    request.session['accessed_dashboard'] = True  
    
    products = Product.objects.all()
    context = { 
        'products': products,
    }

    return render(request, 'dashboard.html', context)

class OrdersView(TemplateView):
    template_name = 'orders.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('accessed_dashboard'):
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

class AccountView(TemplateView):
    template_name = 'account.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('accessed_dashboard'):
            return redirect('dashboard')
        request.session['accessed_account'] = True  
        return super().dispatch(request, *args, **kwargs)
    
    def post(self, request, *args, **kwargs):
        user = request.user
        if 'first_name' in request.POST and 'last_name' in request.POST:
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.save()
            messages.success(request, "Name updated successfully.")
            return redirect('account')

        if 'email' in request.POST:
            email = request.POST.get('email')
            if User.objects.filter(email=email).exclude(id=user.id).exists():
                messages.error(request, "Email is already taken.")
            else:
                user.email = email
                user.save()
                messages.success(request, "Email updated successfully.")
            return redirect('account')

        if 'password' in request.POST:
            old_password = request.POST.get('password')
            new_password = request.POST.get('password-account-new')
            confirm_password = request.POST.get('password-account-renew')
            
            if not user.check_password(old_password):
                messages.error(request, "Old password is incorrect.")
            elif new_password != confirm_password:
                messages.error(request, "New passwords do not match.")
            elif len(new_password) < 9:
                messages.error(request, "New password must contain at least 9 characters.")
            else:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)  
                messages.success(request, "Password updated successfully.")
            return redirect('account')

        return redirect('account')

"""
class CardView(LoginRequiredMixin, TemplateView):
    template_name = 'card.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('official')
        if not request.session.get('accessed_account'):
            return redirect('account') 
        return super().dispatch(request, *args, **kwargs)
"""

class LanguageView(TemplateView):
    template_name = 'language.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('accessed_dashboard'):
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['LANGUAGE'] = [
            ('en', 'English'), ('hy', 'Հայերեն'), ('eu', 'Euskara'), ('bs', 'Bosanski'),
            ('bg', 'Български'), ('ca', 'Català'), ('hr', 'Hrvatski'), 
            ('fr', 'Français'), ('ka', 'Ქართული'), ('it', 'Italiano'), 
            ('kk', 'Қазақ тілі'), ('ky', 'Кыргызча'), ('pl', 'Polski'), 
            ('pt', 'Português'), ('ro', 'Română'), ('ru', 'Русский'), 
            ('sr', 'Српски'), ('es', 'Español'), ('uk', 'Українська')
        ]
        current_language_code = get_language()
        current_language = dict(context['LANGUAGE']).get(current_language_code, 'English')
        context['current_language'] = current_language
        return context

    def post(self, request, *args, **kwargs):
        language = request.POST.get('language', 'en')

        activate(language)
        
        request.session[settings.LANGUAGE_COOKIE_NAME] = language
        response = redirect('language')
        response.set_cookie(settings.LANGUAGE_COOKIE_NAME, language)

        return response

class FAQView(TemplateView):
    template_name = 'faq.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.get('accessed_dashboard'):
            return redirect('dashboard')
        return super().dispatch(request, *args, **kwargs)

class LogoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        request.session.flush()
        return redirect('official')
