from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_student_dynamic, name='add_student_dynamic'),  # Task 3 dynamic form
    path('dashboard/', views.student_data, name='dashboard'),
    path('clear/', views.clear_students, name='clear_students'),
]