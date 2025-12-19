"""Forms for Assessments app."""
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Feedback, VideoSubmission


class VideoSubmissionForm(forms.ModelForm):
    """Form for video submission by students."""
    
    class Meta:
        model = VideoSubmission
        fields = ('video_file', 'notes')
        widgets = {
            'video_file': forms.FileInput(attrs={
                'class': 'block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-red-50 file:text-red-700 hover:file:bg-red-100',
                'accept': 'video/*',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'rows': 3,
                'placeholder': 'Ajoutez des commentaires sur votre soumission (optionnel)...',
            }),
        }
    
    def clean_video_file(self):
        video = self.cleaned_data.get('video_file')
        if video:
            # Check file size (max 100MB)
            if video.size > 100 * 1024 * 1024:
                raise forms.ValidationError(_('Le fichier vidéo ne doit pas dépasser 100 Mo.'))
            
            # Check file extension
            allowed_extensions = ['mp4', 'mov', 'avi', 'webm', 'mkv']
            ext = video.name.split('.')[-1].lower()
            if ext not in allowed_extensions:
                raise forms.ValidationError(
                    _('Format de fichier non supporté. Formats acceptés : %(formats)s'),
                    params={'formats': ', '.join(allowed_extensions)},
                )
        return video


class FeedbackReviewForm(forms.ModelForm):
    """Form for Sensei to review submissions."""
    
    decision = forms.ChoiceField(
        label=_('Décision'),
        choices=[
            ('APPROVED', _('Approuver')),
            ('REJECTED', _('Refuser')),
        ],
        widget=forms.RadioSelect(attrs={
            'class': 'mr-2',
        }),
    )
    
    class Meta:
        model = Feedback
        fields = ('human_score', 'human_comments', 'is_technique_correct', 'improvement_areas')
        widgets = {
            'human_score': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'min': 0,
                'max': 100,
                'placeholder': 'Note de 0 à 100',
            }),
            'human_comments': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'rows': 4,
                'placeholder': 'Vos commentaires sur la technique de l\'élève...',
            }),
            'is_technique_correct': forms.CheckboxInput(attrs={
                'class': 'h-5 w-5 text-red-600 focus:ring-red-500 border-gray-300 rounded',
            }),
            'improvement_areas': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent',
                'rows': 3,
                'placeholder': 'Points à améliorer...',
            }),
        }
