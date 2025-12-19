"""Views for Users app."""
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from apps.assessments.models import VideoSubmission
from apps.courses.models import BeltLevel, Course

from .forms import CustomAuthenticationForm, CustomUserCreationForm, UserProfileForm
from .models import User


class CustomLoginView(LoginView):
    """Custom login view."""
    
    template_name = 'users/login.html'
    authentication_form = CustomAuthenticationForm
    redirect_authenticated_user = True
    
    def get_success_url(self):
        user = self.request.user
        if user.is_sensei or user.is_admin_user:
            return reverse_lazy('users:sensei_dashboard')
        return reverse_lazy('users:dashboard')


class CustomLogoutView(LogoutView):
    """Custom logout view."""
    
    next_page = reverse_lazy('users:login')


class RegisterView(CreateView):
    """User registration view."""
    
    template_name = 'users/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('users:dashboard')
    
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('users:dashboard')
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        response = super().form_valid(form)
        # Assign default belt level (White Belt)
        white_belt = BeltLevel.objects.filter(order=1).first()
        if white_belt:
            self.object.current_belt = white_belt
            self.object.save()
        login(self.request, self.object)
        return response


class DashboardView(LoginRequiredMixin, TemplateView):
    """Student dashboard view."""
    
    template_name = 'users/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get accessible courses
        context['accessible_courses'] = user.get_accessible_courses()
        
        # Get user's submissions
        context['submissions'] = VideoSubmission.objects.filter(
            user=user
        ).select_related('lesson', 'lesson__module', 'lesson__module__course').order_by('-created_at')[:5]
        
        # Get progression stats
        context['total_submissions'] = VideoSubmission.objects.filter(user=user).count()
        context['approved_submissions'] = VideoSubmission.objects.filter(
            user=user, status=VideoSubmission.Status.APPROVED
        ).count()
        context['pending_submissions'] = VideoSubmission.objects.filter(
            user=user, status__in=[
                VideoSubmission.Status.PENDING,
                VideoSubmission.Status.PROCESSING,
                VideoSubmission.Status.AI_PROCESSED,
            ]
        ).count()
        
        # Belt levels for progression display
        context['belt_levels'] = BeltLevel.objects.all().order_by('order')
        
        return context


class SenseiDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    """Sensei/Admin dashboard view for reviewing submissions."""
    
    template_name = 'users/sensei_dashboard.html'
    
    def test_func(self):
        return self.request.user.is_sensei or self.request.user.is_admin_user
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get submissions awaiting review (AI processed)
        context['pending_reviews'] = VideoSubmission.objects.filter(
            status=VideoSubmission.Status.AI_PROCESSED
        ).select_related('user', 'lesson', 'lesson__module', 'lesson__module__course').order_by('-created_at')
        
        # Get all submissions for stats
        context['total_submissions'] = VideoSubmission.objects.count()
        context['approved_count'] = VideoSubmission.objects.filter(
            status=VideoSubmission.Status.APPROVED
        ).count()
        context['rejected_count'] = VideoSubmission.objects.filter(
            status=VideoSubmission.Status.REJECTED
        ).count()
        context['processing_count'] = VideoSubmission.objects.filter(
            status__in=[VideoSubmission.Status.PENDING, VideoSubmission.Status.PROCESSING]
        ).count()
        
        # Recent activity
        context['recent_submissions'] = VideoSubmission.objects.select_related(
            'user', 'lesson'
        ).order_by('-created_at')[:10]
        
        # Students list
        context['students'] = User.objects.filter(role=User.Role.STUDENT).order_by('-created_at')[:10]
        
        return context


class ProfileView(LoginRequiredMixin, TemplateView):
    """User profile view."""
    
    template_name = 'users/profile.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        context['submissions'] = VideoSubmission.objects.filter(
            user=user
        ).select_related('lesson').order_by('-created_at')
        
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """User profile update view."""
    
    template_name = 'users/profile_edit.html'
    form_class = UserProfileForm
    success_url = reverse_lazy('users:profile')
    
    def get_object(self, queryset=None):
        return self.request.user
