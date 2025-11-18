from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('chat/', views.index, name='chat_index'),
    path('chat/api/', views.get_response, name='chat_api'),
]
