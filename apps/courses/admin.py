"""Admin configuration for Courses app."""
from django.contrib import admin
from django.utils.html import format_html

from .models import BeltLevel, Course, Lesson, Module


@admin.register(BeltLevel)
class BeltLevelAdmin(admin.ModelAdmin):
    """BeltLevel admin configuration."""
    
    list_display = ('name', 'name_japanese', 'color_display', 'order')
    list_editable = ('order',)
    ordering = ('order',)
    
    def color_display(self, obj):
        return format_html(
            '<span style="background-color: {}; padding: 5px 15px; border-radius: 3px;">{}</span>',
            obj.color_code,
            obj.color_code,
        )
    color_display.short_description = 'Couleur'


class ModuleInline(admin.TabularInline):
    """Inline for modules in course admin."""
    model = Module
    extra = 1
    ordering = ('order',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Course admin configuration."""
    
    list_display = ('title', 'belt_level', 'total_lessons', 'is_active', 'created_at')
    list_filter = ('belt_level', 'is_active')
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ModuleInline]


class LessonInline(admin.TabularInline):
    """Inline for lessons in module admin."""
    model = Lesson
    extra = 1
    ordering = ('order',)
    prepopulated_fields = {'slug': ('title',)}


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    """Module admin configuration."""
    
    list_display = ('title', 'course', 'module_type', 'order', 'is_active')
    list_filter = ('course', 'module_type', 'is_active')
    search_fields = ('title', 'description')
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    """Lesson admin configuration."""
    
    list_display = ('title', 'module', 'order', 'duration_minutes', 'requires_submission', 'is_active')
    list_filter = ('module__course', 'module', 'requires_submission', 'is_active')
    search_fields = ('title', 'description')
    prepopulated_fields = {'slug': ('title',)}
