"""
User models for SmartDojo.
Custom User Model with role-based access (Student, Sensei, Admin).
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model for SmartDojo.
    Extends Django's AbstractUser with role and belt level tracking.
    """
    
    class Role(models.TextChoices):
        """User roles in the system."""
        STUDENT = 'STUDENT', _('Élève')
        SENSEI = 'SENSEI', _('Sensei')
        ADMIN = 'ADMIN', _('Administrateur')
    
    # Role field
    role = models.CharField(
        _('Rôle'),
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    
    # Profile fields
    avatar = models.ImageField(
        _('Avatar'),
        upload_to='avatars/',
        blank=True,
        null=True,
    )
    bio = models.TextField(
        _('Biographie'),
        blank=True,
        default='',
    )
    phone = models.CharField(
        _('Téléphone'),
        max_length=20,
        blank=True,
        default='',
    )
    
    # Belt level for students (linked to courses.BeltLevel)
    current_belt = models.ForeignKey(
        'courses.BeltLevel',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='students',
        verbose_name=_('Ceinture actuelle'),
    )
    
    # Timestamps
    created_at = models.DateTimeField(_('Date de création'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Date de modification'), auto_now=True)
    
    class Meta:
        verbose_name = _('Utilisateur')
        verbose_name_plural = _('Utilisateurs')
        ordering = ['-created_at']
    
    def __str__(self) -> str:
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"
    
    @property
    def is_student(self) -> bool:
        """Check if user is a student."""
        return self.role == self.Role.STUDENT
    
    @property
    def is_sensei(self) -> bool:
        """Check if user is a sensei."""
        return self.role == self.Role.SENSEI
    
    @property
    def is_admin_user(self) -> bool:
        """Check if user is an admin."""
        return self.role == self.Role.ADMIN or self.is_superuser
    
    def get_accessible_courses(self):
        """
        Get courses accessible to this user based on their belt level.
        Returns all courses for senseis/admins.
        """
        from apps.courses.models import Course
        
        if self.is_sensei or self.is_admin_user:
            return Course.objects.all()
        
        if self.current_belt:
            return Course.objects.filter(
                belt_level__order__lte=self.current_belt.order
            )
        
        # If no belt, only show white belt courses
        return Course.objects.filter(belt_level__order=1)
