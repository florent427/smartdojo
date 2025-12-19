"""Views for Courses app."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from apps.assessments.models import VideoSubmission

from .models import Course, Lesson


class CourseListView(LoginRequiredMixin, ListView):
    """List all accessible courses for the user."""
    
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    
    def get_queryset(self):
        return self.request.user.get_accessible_courses().select_related('belt_level')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['belt_levels'] = set(course.belt_level for course in context['courses'])
        return context


class CourseDetailView(LoginRequiredMixin, DetailView):
    """Display course details with modules and lessons."""
    
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'
    slug_url_kwarg = 'slug'
    
    def get_queryset(self):
        return self.request.user.get_accessible_courses().prefetch_related(
            'modules__lessons'
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get user's submissions for this course
        user_submissions = VideoSubmission.objects.filter(
            user=self.request.user,
            lesson__module__course=self.object,
        ).values_list('lesson_id', 'status')
        
        # Create a dict of lesson_id -> status
        context['submission_status'] = {
            lesson_id: status for lesson_id, status in user_submissions
        }
        
        return context


class LessonDetailView(LoginRequiredMixin, DetailView):
    """Display lesson details with video and submission form."""
    
    template_name = 'courses/lesson_detail.html'
    context_object_name = 'lesson'
    slug_url_kwarg = 'lesson_slug'
    
    def get_queryset(self):
        return Lesson.objects.filter(
            is_active=True,
            module__course__in=self.request.user.get_accessible_courses(),
        ).select_related('module__course')
    
    def get_object(self, queryset=None):
        queryset = self.get_queryset()
        return get_object_or_404(
            queryset,
            slug=self.kwargs['lesson_slug'],
            module__course__slug=self.kwargs['course_slug'],
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get user's submission for this lesson if exists
        context['user_submission'] = VideoSubmission.objects.filter(
            user=self.request.user,
            lesson=self.object,
        ).first()
        
        # Get feedback if submission exists and is reviewed
        if context['user_submission'] and context['user_submission'].feedback:
            context['feedback'] = context['user_submission'].feedback
        
        # Get next lesson
        context['next_lesson'] = self.object.get_next_lesson()
        
        return context
