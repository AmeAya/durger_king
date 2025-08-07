from django.urls import path
from .views import *

urlpatterns = [
    path('', main_view, name='main_url'),
    path('login', login_view, name='login_url'),
    path('logout', logout_view, name='logout_url'),

    path('api/cart', CartApiView.as_view()),
]
