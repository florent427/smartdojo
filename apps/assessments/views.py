"""Views for Assessments app."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DetailView, UpdateView

from apps.courses.models import Lesson

from .forms import FeedbackReviewForm, VideoSubmissionForm
from .models import Feedback, VideoSubmission
from .tasks import process_video_submission


class SubmitVideoView(LoginRequiredMixin, CreateView):
    """View for students to submit video for a lesson."""
    
    model = VideoSubmission
    form_class = VideoSubmissionForm
    template_name = 'assessments/submit_video.html'
    
    def dispatch(self, request, *args, **kwargs):
        self.lesson = get_object_or_404(
            Lesson,
            id=kwargs['lesson_id'],
            is_active=True,
        )
        
        # Check if user has access to this lesson's course
        if self.lesson.module.course not in request.user.get_accessible_courses():
            messages.error(request, "Vous n'avez pas accès à cette leçon.")
            return redirect('courses:course_list')
        
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['lesson'] = self.lesson
        
        # Check for existing submission
        context['existing_submission'] = VideoSubmission.objects.filter(
            user=self.request.user,
            lesson=self.lesson,
        ).first()
        
        return context
    
    def form_valid(self, form):
        # Check for existing submission and update or create
        existing = VideoSubmission.objects.filter(
            user=self.request.user,
            lesson=self.lesson,
        ).first()
        
        if existing:
            # Update existing submission
            existing.video_file = form.cleaned_data['video_file']
            existing.notes = form.cleaned_data['notes']
            existing.status = VideoSubmission.Status.PENDING
            existing.save()
            submission = existing
            messages.success(self.request, "Votre vidéo a été mise à jour et sera analysée.")
        else:
            # Create new submission
            form.instance.user = self.request.user
            form.instance.lesson = self.lesson
            form.instance.status = VideoSubmission.Status.PENDING
            response = super().form_valid(form)
            submission = self.object
            messages.success(self.request, "Votre vidéo a été soumise et sera analysée.")
        
        # Trigger Celery task for AI processing
        task = process_video_submission.delay(submission.id)
        submission.celery_task_id = task.id
        submission.save(update_fields=['celery_task_id'])
        
        return redirect('assessments:submission_detail', pk=submission.pk)
    
    def get_success_url(self):
        return reverse_lazy('assessments:submission_detail', kwargs={'pk': self.object.pk})


class SubmissionDetailView(LoginRequiredMixin, DetailView):
    """View submission details."""
    
    model = VideoSubmission
    template_name = 'assessments/submission_detail.html'
    context_object_name = 'submission'
    
    def get_queryset(self):
        user = self.request.user
        if user.is_sensei or user.is_admin_user:
            return VideoSubmission.objects.all()
        return VideoSubmission.objects.filter(user=user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get feedback if exists
        try:
            context['feedback'] = self.object.feedback
        except Feedback.DoesNotExist:
            context['feedback'] = None
        
        return context


class SubmissionStatusView(LoginRequiredMixin, View):
    """HTMX endpoint to check submission status."""
    
    def get(self, request, pk):
        submission = get_object_or_404(VideoSubmission, pk=pk)
        
        # Check permission
        if submission.user != request.user and not (request.user.is_sensei or request.user.is_admin_user):
            return JsonResponse({'error': 'Permission denied'}, status=403)
        
        return JsonResponse({
            'status': submission.status,
            'status_display': submission.get_status_display(),
            'is_processing': submission.is_processing,
            'is_ai_processed': submission.is_ai_processed,
            'is_approved': submission.is_approved,
            'is_rejected': submission.is_rejected,
        })


class ReviewSubmissionView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """View for Sensei to review a submission."""
    
    model = VideoSubmission
    template_name = 'assessments/review_submission.html'
    context_object_name = 'submission'
    fields = []  # We use a custom form
    
    def test_func(self):
        return self.request.user.is_sensei or self.request.user.is_admin_user
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get or create feedback
        feedback, created = Feedback.objects.get_or_create(
            submission=self.object,
            defaults={'ai_analysis': {}, 'ai_score': None}
        )
        context['feedback'] = feedback
        context['review_form'] = FeedbackReviewForm(instance=feedback)
        
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        feedback, _ = Feedback.objects.get_or_create(submission=self.object)
        
        form = FeedbackReviewForm(request.POST, instance=feedback)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.reviewer = request.user
            feedback.save()
            
            # Update submission status based on decision
            decision = form.cleaned_data.get('decision')
            if decision == 'APPROVED':
                self.object.status = VideoSubmission.Status.APPROVED
                messages.success(request, "La soumission a été approuvée.")
                
                # Unlock next belt level if needed
                self._check_belt_progression()
            else:
                self.object.status = VideoSubmission.Status.REJECTED
                messages.info(request, "La soumission a été refusée.")
            
            self.object.reviewed_at = timezone.now()
            self.object.save()
            
            return redirect('users:sensei_dashboard')
        
        context = self.get_context_data()
        context['review_form'] = form
        return self.render_to_response(context)
    
    def _check_belt_progression(self):
        """Check if student should progress to next belt level."""
        user = self.object.user
        course = self.object.lesson.module.course
        
        # Count approved lessons in this course
        total_lessons = course.total_lessons
        approved_lessons = VideoSubmission.objects.filter(
            user=user,
            lesson__module__course=course,
            status=VideoSubmission.Status.APPROVED,
        ).count()
        
        # If all lessons approved, consider belt progression
        if approved_lessons >= total_lessons:
            from apps.courses.models import BeltLevel
            next_belt = BeltLevel.objects.filter(
                order__gt=course.belt_level.order
            ).first()
            
            if next_belt and (not user.current_belt or next_belt.order > user.current_belt.order):
                user.current_belt = next_belt
                user.save()
                messages.success(
                    self.request,
                    f"Félicitations ! {user.username} a obtenu la {next_belt.name} !"
                )


class ApproveSubmissionView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Quick approve endpoint for HTMX."""
    
    def test_func(self):
        return self.request.user.is_sensei or self.request.user.is_admin_user
    
    def post(self, request, pk):
        submission = get_object_or_404(VideoSubmission, pk=pk)
        
        # Create feedback if not exists
        feedback, _ = Feedback.objects.get_or_create(
            submission=submission,
            defaults={
                'reviewer': request.user,
                'is_technique_correct': True,
                'human_comments': 'Approuvé',
            }
        )
        if not feedback.reviewer:
            feedback.reviewer = request.user
            feedback.is_technique_correct = True
            feedback.save()
        
        submission.status = VideoSubmission.Status.APPROVED
        submission.reviewed_at = timezone.now()
        submission.save()
        
        messages.success(request, "Soumission approuvée.")
        
        if request.headers.get('HX-Request'):
            return JsonResponse({'status': 'approved'})
        return redirect('users:sensei_dashboard')


class RejectSubmissionView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Quick reject endpoint for HTMX."""
    
    def test_func(self):
        return self.request.user.is_sensei or self.request.user.is_admin_user
    
    def post(self, request, pk):
        submission = get_object_or_404(VideoSubmission, pk=pk)
        
        # Create feedback if not exists
        feedback, _ = Feedback.objects.get_or_create(
            submission=submission,
            defaults={
                'reviewer': request.user,
                'is_technique_correct': False,
                'human_comments': request.POST.get('reason', 'Technique à retravailler'),
            }
        )
        if not feedback.reviewer:
            feedback.reviewer = request.user
            feedback.is_technique_correct = False
            feedback.human_comments = request.POST.get('reason', 'Technique à retravailler')
            feedback.save()
        
        submission.status = VideoSubmission.Status.REJECTED
        submission.reviewed_at = timezone.now()
        submission.save()
        
        messages.info(request, "Soumission refusée.")
        
        if request.headers.get('HX-Request'):
            return JsonResponse({'status': 'rejected'})
        return redirect('users:sensei_dashboard')
