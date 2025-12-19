# SmartDojo 🥋

**SmartDojo** est une plateforme LMS (Learning Management System) pour l'enseignement du Karaté en ligne. Elle permet aux élèves de soumettre des vidéos de leurs techniques, qui sont analysées par une IA puis validées par un Sensei.

## 🎯 Fonctionnalités

- **Authentification** : Inscription et connexion des utilisateurs
- **Rôles** : Élève, Sensei, Administrateur
- **Système de ceintures** : Progression de la ceinture blanche à la ceinture noire
- **Cours structurés** : Cours → Modules → Leçons
- **Soumission vidéo** : Upload de vidéos par les élèves
- **Analyse IA** : Traitement asynchrone avec Celery (placeholder MediaPipe)
- **Validation humaine** : Interface Sensei pour réviser et valider les soumissions
- **Dashboard** : Tableaux de bord pour élèves et senseis

## 🛠️ Stack Technique

- **Backend** : Python 3.11+, Django 5.x
- **Frontend** : Django Templates + HTMX + TailwindCSS
- **Base de données** : PostgreSQL
- **Asynchrone** : Celery + Redis
- **Conteneurisation** : Docker + Docker Compose

## 📁 Structure du Projet

```
smartdojo/
├── config/                 # Configuration Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── celery.py
├── apps/
│   ├── users/             # Gestion utilisateurs et authentification
│   ├── courses/           # Cours, modules, leçons, ceintures
│   └── assessments/       # Soumissions vidéo et feedback
├── templates/             # Templates Django
├── static/                # Fichiers statiques
├── media/                 # Fichiers uploadés
├── requirements/          # Dépendances Python
├── Dockerfile
├── docker-compose.yml
└── manage.py
```

## 🚀 Installation

### Avec Docker (Recommandé)

1. **Cloner le projet**
```bash
git clone <repository-url>
cd smartdojo
```

2. **Copier le fichier d'environnement**
```bash
cp .env.example .env
```

3. **Lancer les services**
```bash
docker-compose up -d
```

4. **Initialiser les données**
```bash
docker-compose exec web python manage.py init_data
```

5. **Accéder à l'application**
- Application : http://localhost:8000
- Admin Django : http://localhost:8000/admin

### Sans Docker (Développement local)

1. **Créer un environnement virtuel**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. **Installer les dépendances**
```bash
pip install -r requirements/development.txt
```

3. **Configurer PostgreSQL et Redis**
```bash
# Assurez-vous que PostgreSQL et Redis sont installés et en cours d'exécution
```

4. **Configurer les variables d'environnement**
```bash
cp .env.example .env
# Modifier .env avec vos paramètres locaux
```

5. **Appliquer les migrations**
```bash
python manage.py migrate
```

6. **Initialiser les données**
```bash
python manage.py init_data
```

7. **Lancer le serveur**
```bash
python manage.py runserver
```

8. **Lancer Celery (dans un autre terminal)**
```bash
celery -A config worker -l INFO
```

## 👥 Comptes de Test

Après l'initialisation des données :

| Rôle | Username | Password | Description |
|------|----------|----------|-------------|
| Admin | admin | admin123 | Accès complet |
| Sensei | sensei | sensei123 | Révision des soumissions |
| Élève | student | student123 | Soumission de vidéos |

## 📚 Modèles de Données

### Users App
- **User** : Utilisateur personnalisé avec rôle (Student, Sensei, Admin)

### Courses App
- **BeltLevel** : Niveaux de ceinture (Blanche → Noire)
- **Course** : Cours liés à un niveau de ceinture
- **Module** : Sections d'un cours (Kihon, Kata, Kumite)
- **Lesson** : Leçons individuelles avec contenu vidéo

### Assessments App
- **VideoSubmission** : Soumissions vidéo des élèves
- **Feedback** : Retours IA et humains sur les soumissions

## 🔄 Pipeline de Traitement Vidéo

1. L'élève soumet une vidéo pour une leçon
2. Une tâche Celery `process_video_submission` est déclenchée
3. L'IA analyse la vidéo (placeholder avec `time.sleep(5)`)
4. Le statut passe à "AI_PROCESSED"
5. Le Sensei révise et approuve/refuse la soumission
6. Si approuvé, la leçon est validée pour l'élève

## 🤖 Intégration MediaPipe (TODO)

Le fichier `apps/assessments/tasks.py` contient un placeholder pour l'intégration MediaPipe :

```python
# ============================================================
# PLACEHOLDER: MediaPipe AI Analysis
# Replace this section with actual MediaPipe pose estimation
# ============================================================
```

Pour intégrer MediaPipe :
1. Installer `mediapipe`
2. Implémenter l'analyse de pose dans la fonction `process_video_submission`
3. Extraire les angles des articulations
4. Comparer avec les techniques de référence
5. Générer un score et des commentaires

## 🔒 Sécurité

- Changez `SECRET_KEY` en production
- Désactivez `DEBUG` en production
- Configurez `ALLOWED_HOSTS` correctement
- Utilisez HTTPS en production

## 📝 Licence

Ce projet est sous licence MIT.

## 🙏 Remerciements

- Django Software Foundation
- HTMX
- TailwindCSS
- Celery Project
