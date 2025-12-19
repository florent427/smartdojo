"""URL configuration for Courses app."""
from django.urls import path

from . import views

app_name = 'courses'

urlpatterns = [
    # Course listing
    path('', views.CourseListView.as_view(), name='course_list'),
    path('<slug:slug>/', views.CourseDetailView.as_view(), name='course_detail'),
    
    # Lesson views
    path('<slug:course_slug>/lesson/<slug:lesson_slug>/', views.LessonDetailView.as_view(), name='lesson_detail'),
]
