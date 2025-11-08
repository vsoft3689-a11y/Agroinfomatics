from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from accounts.forms import EmailAuthenticationForm

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('upload/', views.upload_data, name='upload_data'),
    path('train/', views.train_model, name='train_model'),
    path('predict/', views.predict, name='predict'),
    path('visualize/', views.visualize, name='visualize'),
    # Auth
    path('accounts/login/', auth_views.LoginView.as_view(template_name='login.html', authentication_form=EmailAuthenticationForm), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('accounts/signup/', views.signup, name='signup'),
    # History and reports
    path('history/', views.history, name='history'),
    path('history/export/', views.export_history_csv, name='export_history_csv'),
]
