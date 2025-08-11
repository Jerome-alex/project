from django.urls import path
from . import views

app_name = 'timetable'
urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('generate/', views.generate_timetable, name='generate_timetable'),
    path('download/pdf/', views.download_pdf, name='download_pdf'),
    path('send-message/', views.send_message, name='send_message'),
]
