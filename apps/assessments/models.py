"""
Assessment models for SmartDojo.
Handles video submissions and feedback from AI/Sensei.
"""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class VideoSubmission(models.Model):
    """
    Video submission model for student technique demonstrations.
    Tracks the submission through the review pipeline.
    """
    
    class Status(models.TextChoices):
        """Submission status choices."""
        PENDING = 'PENDING', _('En attente')
        PROCESSING = 'PROCESSING', _('En cours de traitement')
        AI_PROCESSED = 'AI_PROCESSED', _('Analysé par IA')
        APPROVED = 'APPROVED', _('Approuvé')
        REJECTED = 'REJECTED', _('Refusé')
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name=_('Utilisateur'),
    )
    lesson = models.ForeignKey(
        'courses.Lesson',
        on_delete=models.CASCADE,
        related_name='submissions',
        verbose_name=_('Leçon'),
    )
    video_file = models.FileField(
        _('Fichier vidéo'),
        upload_to='submissions/videos/%Y/%m/',
    )
    status = models.CharField(
        _('Statut'),
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
    )
    notes = models.TextField(
        _('Notes de l\'élève'),
        blank=True,
        default='',
        help_text=_('Commentaires optionnels de l\'élève'),
    )
    
    # Celery task tracking
    celery_task_id = models.CharField(
        _('ID de tâche Celery'),
        max_length=255,
        blank=True,
        default='',
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Date de soumission'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    processed_at = models.DateTimeField(_('Date de traitement IA'), null=True, blank=True)
    reviewed_at = models.DateTimeField(_('Date de révision'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Soumission vidéo')
        verbose_name_plural = _('Soumissions vidéo')
        ordering = ['-created_at']
        # One submission per user per lesson (can resubmit by updating)
        unique_together = ['user', 'lesson']
    
    def __str__(self) -> str:
        return f"{self.user.username} - {self.lesson.title} ({self.get_status_display()})"
    
    @property
    def is_pending(self) -> bool:
        """Check if submission is pending."""
        return self.status == self.Status.PENDING
    
    @property
    def is_processing(self) -> bool:
        """Check if submission is being processed."""
        return self.status == self.Status.PROCESSING
    
    @property
    def is_ai_processed(self) -> bool:
        """Check if AI has processed the submission."""
        return self.status == self.Status.AI_PROCESSED
    
    @property
    def is_approved(self) -> bool:
        """Check if submission is approved."""
        return self.status == self.Status.APPROVED
    
    @property
    def is_rejected(self) -> bool:
        """Check if submission is rejected."""
        return self.status == self.Status.REJECTED
    
    @property
    def needs_review(self) -> bool:
        """Check if submission needs human review."""
        return self.status == self.Status.AI_PROCESSED


class Feedback(models.Model):
    """
    Feedback model for video submissions.
    Contains both AI analysis and human review.
    """
    
    submission = models.OneToOneField(
        VideoSubmission,
        on_delete=models.CASCADE,
        related_name='feedback',
        verbose_name=_('Soumission'),
    )
    
    # AI Analysis data
    ai_analysis = models.JSONField(
        _('Analyse IA'),
        default=dict,
        blank=True,
        help_text=_('Données JSON de l\'analyse MediaPipe (angles, erreurs, etc.)'),
    )
    ai_score = models.FloatField(
        _('Score IA'),
        null=True,
        blank=True,
        help_text=_('Score automatique de 0 à 100'),
    )
    ai_comments = models.TextField(
        _('Commentaires IA'),
        blank=True,
        default='',
    )
    
    # Human Review
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviews',
        verbose_name=_('Évaluateur'),
    )
    human_score = models.PositiveIntegerField(
        _('Note du Sensei'),
        null=True,
        blank=True,
        help_text=_('Note de 0 à 100'),
    )
    human_comments = models.TextField(
        _('Commentaires du Sensei'),
        blank=True,
        default='',
    )
    
    # Final decision
    is_technique_correct = models.BooleanField(
        _('Technique correcte'),
        null=True,
        blank=True,
    )
    improvement_areas = models.TextField(
        _('Points à améliorer'),
        blank=True,
        default='',
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Date de création'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    
    class Meta:
        verbose_name = _('Feedback')
        verbose_name_plural = _('Feedbacks')
    
    def __str__(self) -> str:
        return f"Feedback pour {self.submission}"
    
    @property
    def final_score(self) -> float | None:
        """Get the final score (human score takes precedence)."""
        return self.human_score if self.human_score is not None else self.ai_score
