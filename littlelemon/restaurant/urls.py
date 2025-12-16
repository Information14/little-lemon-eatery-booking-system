from . import views
from django.urls import path, include
from .views import OrdersView, AccountView, LanguageView, FAQView, LogoutView, SignUpView, SignInView, ForgotPasswordView 



urlpatterns = [
    path('', views.official, name="official"),

    path('sign-up', SignUpView.as_view(), name="sign-up"),

    path('sign-in', SignInView.as_view(), name="sign-in"),

    path('social_login_redirect/<str:provider>/', views.social_login_redirect, name='social_login_redirect'),

    path('forgot-password', ForgotPasswordView.as_view(), name='forgot-password'),

    path('password-reset-sent/<str:reset_id>/', views.password_reset_sent, name='password-reset-sent'),

    path('reset-password/<str:reset_id>/', views.reset_password, name='reset-password'),

    path('dashboard', views.dashboard, name="dashboard"),

    path('past-orders', OrdersView.as_view(), name="orders"),

    path('profile/personal-information', AccountView.as_view(), name="account"),

    path('profile/language', LanguageView.as_view(), name="language"),

    path('docs/faq', FAQView.as_view(), name="faq"),

    path('logout', LogoutView.as_view(), name='logout'),
]
