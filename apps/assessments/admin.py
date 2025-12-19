"""Admin configuration for Assessments app."""
from django.contrib import admin
from django.utils.html import format_html

from .models import Feedback, VideoSubmission


class FeedbackInline(admin.StackedInline):
    """Inline for feedback in submission admin."""
    model = Feedback
    extra = 0
    readonly_fields = ('ai_analysis', 'ai_score', 'ai_comments', 'created_at')


@admin.register(VideoSubmission)
class VideoSubmissionAdmin(admin.ModelAdmin):
    """VideoSubmission admin configuration."""
    
    list_display = ('user', 'lesson', 'status_badge', 'created_at', 'processed_at', 'reviewed_at')
    list_filter = ('status', 'lesson__module__course', 'created_at')
    search_fields = ('user__username', 'user__email', 'lesson__title')
    readonly_fields = ('celery_task_id', 'created_at', 'updated_at', 'processed_at', 'reviewed_at')
    inlines = [FeedbackInline]
    
    def status_badge(self, obj):
        colors = {
            'PENDING': '#FCD34D',
            'PROCESSING': '#60A5FA',
            'AI_PROCESSED': '#A78BFA',
            'APPROVED': '#34D399',
            'REJECTED': '#F87171',
        }
        return format_html(
            '<span style="background-color: {}; padding: 3px 10px; border-radius: 10px; color: #1F2937;">{}</span>',
            colors.get(obj.status, '#9CA3AF'),
            obj.get_status_display(),
        )
    status_badge.short_description = 'Statut'


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Feedback admin configuration."""
    
    list_display = ('submission', 'ai_score', 'human_score', 'is_technique_correct', 'reviewer')
    list_filter = ('is_technique_correct', 'reviewer')
    search_fields = ('submission__user__username', 'submission__lesson__title')
    readonly_fields = ('ai_analysis', 'ai_score', 'ai_comments', 'created_at', 'updated_at')
