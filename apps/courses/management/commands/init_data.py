"""
Management command to initialize SmartDojo with sample data.
Creates belt levels, courses, modules, and lessons.
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.courses.models import BeltLevel, Course, Lesson, Module
from apps.users.models import User


class Command(BaseCommand):
    """Initialize SmartDojo with sample data."""
    
    help = 'Initialize SmartDojo with belt levels, courses, and sample data'
    
    def handle(self, *args, **options):
        self.stdout.write('Initializing SmartDojo data...')
        
        # Create belt levels
        self.create_belt_levels()
        
        # Create courses
        self.create_courses()
        
        # Create superuser if not exists
        self.create_superuser()
        
        self.stdout.write(self.style.SUCCESS('SmartDojo data initialized successfully!'))
    
    def create_belt_levels(self):
        """Create karate belt levels."""
        belt_levels = [
            {'name': 'Ceinture Blanche', 'name_japanese': 'Shiro Obi', 'color_code': '#FFFFFF', 'order': 1},
            {'name': 'Ceinture Jaune', 'name_japanese': 'Kiiro Obi', 'color_code': '#FDE047', 'order': 2},
            {'name': 'Ceinture Orange', 'name_japanese': 'Orenji Obi', 'color_code': '#FB923C', 'order': 3},
            {'name': 'Ceinture Verte', 'name_japanese': 'Midori Obi', 'color_code': '#22C55E', 'order': 4},
            {'name': 'Ceinture Bleue', 'name_japanese': 'Ao Obi', 'color_code': '#3B82F6', 'order': 5},
            {'name': 'Ceinture Marron', 'name_japanese': 'Chairo Obi', 'color_code': '#92400E', 'order': 6},
            {'name': 'Ceinture Noire', 'name_japanese': 'Kuro Obi', 'color_code': '#1F2937', 'order': 7},
        ]
        
        for belt_data in belt_levels:
            belt, created = BeltLevel.objects.get_or_create(
                order=belt_data['order'],
                defaults=belt_data
            )
            if created:
                self.stdout.write(f'  Created belt level: {belt.name}')
    
    def create_courses(self):
        """Create sample courses with modules and lessons."""
        white_belt = BeltLevel.objects.get(order=1)
        yellow_belt = BeltLevel.objects.get(order=2)
        
        # White Belt Course
        course1, created = Course.objects.get_or_create(
            slug='fondamentaux-karate',
            defaults={
                'title': 'Fondamentaux du Karaté',
                'description': 'Apprenez les bases essentielles du Karaté : positions, déplacements et techniques de base.',
                'belt_level': white_belt,
            }
        )
        
        if created:
            self.stdout.write(f'  Created course: {course1.title}')
            
            # Kihon Module
            module1 = Module.objects.create(
                course=course1,
                title='Kihon - Techniques de base',
                module_type=Module.ModuleType.KIHON,
                description='Les techniques fondamentales du Karaté.',
                order=1,
            )
            
            lessons_kihon = [
                ('Zenkutsu-dachi', 'Position avant fondamentale. Apprenez la position de base la plus utilisée en Karaté.'),
                ('Oi-zuki', 'Coup de poing direct en avançant. Technique de base pour frapper en déplacement.'),
                ('Gedan-barai', 'Blocage bas. Technique défensive pour protéger le bas du corps.'),
                ('Age-uke', 'Blocage haut. Technique défensive pour protéger la tête.'),
            ]
            
            for i, (title, desc) in enumerate(lessons_kihon, 1):
                Lesson.objects.create(
                    module=module1,
                    title=title,
                    slug=slugify(title),
                    description=desc,
                    order=i,
                    duration_minutes=10,
                    requires_submission=True,
                )
            
            # Kata Module
            module2 = Module.objects.create(
                course=course1,
                title='Taikyoku Shodan',
                module_type=Module.ModuleType.KATA,
                description='Premier kata de base, idéal pour les débutants.',
                order=2,
            )
            
            lessons_kata = [
                ('Introduction au Kata', 'Comprendre ce qu\'est un kata et son importance dans l\'apprentissage.'),
                ('Taikyoku Shodan - Partie 1', 'Première moitié du kata avec les mouvements de base.'),
                ('Taikyoku Shodan - Partie 2', 'Seconde moitié du kata et enchaînement complet.'),
            ]
            
            for i, (title, desc) in enumerate(lessons_kata, 1):
                Lesson.objects.create(
                    module=module2,
                    title=title,
                    slug=slugify(title),
                    description=desc,
                    order=i,
                    duration_minutes=15,
                    requires_submission=True,
                )
        
        # Yellow Belt Course
        course2, created = Course.objects.get_or_create(
            slug='techniques-intermediaires',
            defaults={
                'title': 'Techniques Intermédiaires',
                'description': 'Perfectionnez vos techniques et apprenez de nouveaux mouvements pour progresser vers la ceinture jaune.',
                'belt_level': yellow_belt,
            }
        )
        
        if created:
            self.stdout.write(f'  Created course: {course2.title}')
            
            module3 = Module.objects.create(
                course=course2,
                title='Kihon Avancé',
                module_type=Module.ModuleType.KIHON,
                description='Techniques de base avancées.',
                order=1,
            )
            
            lessons_advanced = [
                ('Mae-geri', 'Coup de pied frontal. Technique de jambe fondamentale.'),
                ('Yoko-geri', 'Coup de pied latéral. Technique puissante pour attaquer sur le côté.'),
                ('Soto-uke', 'Blocage extérieur. Technique défensive pour dévier les attaques.'),
            ]
            
            for i, (title, desc) in enumerate(lessons_advanced, 1):
                Lesson.objects.create(
                    module=module3,
                    title=title,
                    slug=slugify(title),
                    description=desc,
                    order=i,
                    duration_minutes=12,
                    requires_submission=True,
                )
    
    def create_superuser(self):
        """Create a superuser for testing."""
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@smartdojo.com',
                password='admin123',
                first_name='Admin',
                last_name='SmartDojo',
                role=User.Role.ADMIN,
            )
            self.stdout.write('  Created superuser: admin / admin123')
        
        # Create a sensei user
        if not User.objects.filter(username='sensei').exists():
            sensei = User.objects.create_user(
                username='sensei',
                email='sensei@smartdojo.com',
                password='sensei123',
                first_name='Maître',
                last_name='Tanaka',
                role=User.Role.SENSEI,
            )
            self.stdout.write('  Created sensei: sensei / sensei123')
        
        # Create a student user
        if not User.objects.filter(username='student').exists():
            white_belt = BeltLevel.objects.filter(order=1).first()
            student = User.objects.create_user(
                username='student',
                email='student@smartdojo.com',
                password='student123',
                first_name='Élève',
                last_name='Dupont',
                role=User.Role.STUDENT,
                current_belt=white_belt,
            )
            self.stdout.write('  Created student: student / student123')
