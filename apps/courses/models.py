"""
Course models for SmartDojo.
Handles belt levels, courses, modules, and lessons.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class BeltLevel(models.Model):
    """
    Belt level model representing karate belt progression.
    Examples: White Belt, Yellow Belt, Orange Belt, etc.
    """
    
    name = models.CharField(
        _('Nom'),
        max_length=50,
        unique=True,
    )
    name_japanese = models.CharField(
        _('Nom japonais'),
        max_length=50,
        blank=True,
        default='',
        help_text=_('Ex: Shiro Obi (ceinture blanche)'),
    )
    color_code = models.CharField(
        _('Code couleur'),
        max_length=7,
        default='#FFFFFF',
        help_text=_('Code hexadécimal de la couleur'),
    )
    order = models.PositiveIntegerField(
        _('Ordre'),
        unique=True,
        help_text=_('Ordre de progression (1 = débutant)'),
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        default='',
    )
    
    class Meta:
        verbose_name = _('Niveau de ceinture')
        verbose_name_plural = _('Niveaux de ceinture')
        ordering = ['order']
    
    def __str__(self) -> str:
        return f"{self.name} ({self.name_japanese})" if self.name_japanese else self.name


class Course(models.Model):
    """
    Course model representing a complete training course.
    Each course is linked to a specific belt level.
    """
    
    title = models.CharField(
        _('Titre'),
        max_length=200,
    )
    slug = models.SlugField(
        _('Slug'),
        max_length=200,
        unique=True,
    )
    description = models.TextField(
        _('Description'),
    )
    belt_level = models.ForeignKey(
        BeltLevel,
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name=_('Niveau de ceinture'),
    )
    thumbnail = models.ImageField(
        _('Miniature'),
        upload_to='courses/thumbnails/',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
    )
    created_at = models.DateTimeField(_('Date de création'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    
    class Meta:
        verbose_name = _('Cours')
        verbose_name_plural = _('Cours')
        ordering = ['belt_level__order', 'title']
    
    def __str__(self) -> str:
        return f"{self.title} - {self.belt_level.name}"
    
    @property
    def total_lessons(self) -> int:
        """Get total number of lessons in this course."""
        return Lesson.objects.filter(module__course=self).count()


class Module(models.Model):
    """
    Module model representing a section within a course.
    Examples: Katas, Kihon, Kumite, etc.
    """
    
    class ModuleType(models.TextChoices):
        """Types of training modules."""
        KIHON = 'KIHON', _('Kihon (Techniques de base)')
        KATA = 'KATA', _('Kata (Formes)')
        KUMITE = 'KUMITE', _('Kumite (Combat)')
        BUNKAI = 'BUNKAI', _('Bunkai (Applications)')
        OTHER = 'OTHER', _('Autre')
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='modules',
        verbose_name=_('Cours'),
    )
    title = models.CharField(
        _('Titre'),
        max_length=200,
    )
    module_type = models.CharField(
        _('Type de module'),
        max_length=10,
        choices=ModuleType.choices,
        default=ModuleType.OTHER,
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        default='',
    )
    order = models.PositiveIntegerField(
        _('Ordre'),
        default=1,
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
    )
    created_at = models.DateTimeField(_('Date de création'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    
    class Meta:
        verbose_name = _('Module')
        verbose_name_plural = _('Modules')
        ordering = ['course', 'order']
        unique_together = ['course', 'order']
    
    def __str__(self) -> str:
        return f"{self.course.title} - {self.title}"


class Lesson(models.Model):
    """
    Lesson model representing individual learning content.
    Contains video content and description for each technique.
    """
    
    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name='lessons',
        verbose_name=_('Module'),
    )
    title = models.CharField(
        _('Titre'),
        max_length=200,
    )
    slug = models.SlugField(
        _('Slug'),
        max_length=200,
    )
    description = models.TextField(
        _('Description'),
    )
    video_url = models.URLField(
        _('URL de la vidéo'),
        blank=True,
        default='',
        help_text=_('URL YouTube ou Vimeo'),
    )
    video_file = models.FileField(
        _('Fichier vidéo'),
        upload_to='courses/videos/',
        blank=True,
        null=True,
        help_text=_('Fichier vidéo local (optionnel)'),
    )
    duration_minutes = models.PositiveIntegerField(
        _('Durée (minutes)'),
        default=0,
    )
    order = models.PositiveIntegerField(
        _('Ordre'),
        default=1,
    )
    requires_submission = models.BooleanField(
        _('Soumission requise'),
        default=True,
        help_text=_('L\'élève doit soumettre une vidéo pour valider cette leçon'),
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
    )
    created_at = models.DateTimeField(_('Date de création'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    
    class Meta:
        verbose_name = _('Leçon')
        verbose_name_plural = _('Leçons')
        ordering = ['module', 'order']
        unique_together = ['module', 'slug']
    
    def __str__(self) -> str:
        return f"{self.module.title} - {self.title}"
    
    def get_next_lesson(self):
        """Get the next lesson in the module or course."""
        # Try to get next lesson in same module
        next_in_module = Lesson.objects.filter(
            module=self.module,
            order__gt=self.order,
            is_active=True,
        ).first()
        
        if next_in_module:
            return next_in_module
        
        # Try to get first lesson of next module
        next_module = Module.objects.filter(
            course=self.module.course,
            order__gt=self.module.order,
            is_active=True,
        ).first()
        
        if next_module:
            return next_module.lessons.filter(is_active=True).first()
        
        return None
