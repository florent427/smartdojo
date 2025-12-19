"""URL configuration for Assessments app."""
from django.urls import path

from . import views

app_name = 'assessments'

urlpatterns = [
    # Student submission
    path('submit/<int:lesson_id>/', views.SubmitVideoView.as_view(), name='submit_video'),
    path('submission/<int:pk>/', views.SubmissionDetailView.as_view(), name='submission_detail'),
    path('submission/<int:pk>/status/', views.SubmissionStatusView.as_view(), name='submission_status'),
    
    # Sensei review
    path('review/<int:pk>/', views.ReviewSubmissionView.as_view(), name='review_submission'),
    path('review/<int:pk>/approve/', views.ApproveSubmissionView.as_view(), name='approve_submission'),
    path('review/<int:pk>/reject/', views.RejectSubmissionView.as_view(), name='reject_submission'),
]
