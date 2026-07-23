# Smart Student Recognition & Intruder Detection System
## Deployment Guide

### Prerequisites
- Python 3.12+
- Redis 7+
- PostgreSQL 15+ (optional, SQLite works for development)
- CUDA-capable GPU (optional, for faster face recognition)

---

### Quick Start (Development)

```bash
# 1. Clone and enter project
cd smart_recognition

# 2. Create virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
copy .env.example .env
# Edit .env with your settings

# 5. Run migrations
python manage.py makemigrations accounts students attendance recognition cameras security alerts reports dashboard
python manage.py migrate

# 6. Seed initial data
python manage.py seed_data

# 7. Create superuser
python manage.py createsuperuser

# 8. Collect static files
python manage.py collectstatic

# 9. Start Redis (required for WebSockets & Celery)
# Windows: Download Redis from https://github.com/microsoftarchive/redis/releases
# Linux: sudo systemctl start redis

# 10. Start Celery worker (in separate terminal)
celery -A config worker -l info

# 11. Start development server (with ASGI for WebSockets)
daphne -b 0.0.0.0 -p 8000 config.asgi:application
# Alternative: python manage.py runserver (HTTP only, no WebSockets)
```

---

### Docker Deployment (Production)

```bash
# Build and start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Seed data
docker-compose exec web python manage.py seed_data

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput

# View logs
docker-compose logs -f web celery

# Stop all services
docker-compose down
```

---

### Manual Production Deployment

```bash
# System dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y python3.12 python3.12-venv nginx redis-server postgresql postgresql-contrib

# System dependencies for OpenCV
sudo apt-get install -y libgl1-mesa-glx libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1

# Clone and setup
git clone <repo-url> /opt/smart_recognition
cd /opt/smart_recognition
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Database setup
sudo -u postgres createdb smart_recognition
sudo -u postgres createuser smart_user -P
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE smart_recognition TO smart_user;"

# Configure .env
cp .env.example .env
# Edit DB settings for PostgreSQL

# Migrate & collect static
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py seed_data
python manage.py createsuperuser

# Gunicorn service (HTTP)
gunicorn config.wsgi:application --workers 3 --bind unix:/tmp/smart_recognition.sock

# Daphne service (WebSockets + HTTP)
daphne -u /tmp/daphne.sock config.asgi:application

# Nginx configuration
# See below for sample nginx.conf

# Supervisor (process manager)
# /etc/supervisor/conf.d/smart_recognition.conf
```

---

### Nginx Configuration

```nginx
upstream django_app {
    server unix:/tmp/smart_recognition.sock;
}

upstream daphne_app {
    server unix:/tmp/daphne.sock;
}

server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 100M;

    location /static/ {
        alias /opt/smart_recognition/staticfiles/;
        expires 30d;
    }

    location /media/ {
        alias /opt/smart_recognition/media/;
    }

    location /ws/ {
        proxy_pass http://daphne_app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 86400;
    }

    location / {
        proxy_pass http://django_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

### Supervisor Configuration

```ini
[program:smart_recognition]
command=/opt/smart_recognition/venv/bin/gunicorn config.wsgi:application --workers 3 --bind unix:/tmp/smart_recognition.sock
directory=/opt/smart_recognition
user=www-data
autostart=true
autorestart=true
stopsignal=QUIT
stdout_logfile=/var/log/smart_recognition/gunicorn.log
stderr_logfile=/var/log/smart_recognition/gunicorn.err

[program:smart_recognition_daphne]
command=/opt/smart_recognition/venv/bin/daphne -u /tmp/daphne.sock config.asgi:application
directory=/opt/smart_recognition
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/smart_recognition/daphne.log
stderr_logfile=/var/log/smart_recognition/daphne.err

[program:smart_recognition_celery]
command=/opt/smart_recognition/venv/bin/celery -A config worker -l info
directory=/opt/smart_recognition
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/smart_recognition/celery.log
stderr_logfile=/var/log/smart_recognition/celery.err
```

---

### Default Credentials (After seed_data)
- **Admin**: username=`admin`, password=`admin123`
- **Security Officer**: username=`security`, password=`security123`
- **Teacher**: username=`teacher`, password=`teacher123`

---

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         Nginx                                │
│                    (Reverse Proxy)                           │
└──────┬──────────────────────────────────┬───────────────────┘
       │ HTTP                             │ WebSocket
       ▼                                  ▼
┌──────────────┐                  ┌──────────────┐
│   Gunicorn   │                  │   Daphne     │
│   (WSGI)     │                  │   (ASGI)     │
└──────┬───────┘                  └──────┬───────┘
       │                                 │
       ▼                                  ▼
┌─────────────────────────────────────────────────────────────┐
│                     Django Application                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐   │
│  │ Accounts  │ │ Students │ │Attendance│ │  Recognition  │   │
│  ├──────────┤ ├──────────┤ ├──────────┤ ├──────────────┤   │
│  │ Cameras  │ │ Security │ │  Alerts  │ │   Reports    │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              Face Engine / Camera Service             │   │
│  │              Recognition Service / Alarm              │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
       │                    │
       ▼                    ▼
┌──────────────┐   ┌──────────────┐
│  PostgreSQL  │   │    Redis     │
│  (Database)  │   │  (Cache/WS)  │
└──────────────┘   └──────────────┘
```

---

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/students/` | GET/POST | List/Create students |
| `/api/students/{id}/` | GET/PUT/DELETE | Student CRUD |
| `/api/students/faces/` | POST | Register face |
| `/api/attendance/` | GET/POST | Attendance records |
| `/api/attendance/mark/` | POST | Mark attendance |
| `/api/attendance/today/` | GET | Today's attendance |
| `/api/recognition/logs/` | GET | Recognition logs |
| `/api/recognition/unknown/` | GET | Unknown persons |
| `/api/security/incidents/` | GET/POST | Security incidents |
| `/api/alerts/` | GET | Alerts |
| `/api/reports/generate/` | POST | Generate report |

---

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `ws://host/ws/attendance/` | Live attendance updates |
| `ws://host/ws/alerts/` | Live alerts & alarms |
| `ws://host/ws/recognition/` | Live recognition results |
| `ws://host/ws/camera/{id}/` | Live camera feed |

---

### Face Recognition Settings (config/settings.py)

```python
FACE_RECOGNITION = {
    "MODEL_NAME": "buffalo_l",          # InsightFace model
    "DETECTION_THRESHOLD": 0.6,         # Face detection threshold
    "RECOGNITION_THRESHOLD": 0.45,      # Recognition match threshold
    "MIN_FACE_SIZE": 80,                # Minimum face pixels
    "MAX_FACES_PER_FRAME": 10,          # Max faces to process
    "SKIP_FRAMES": 2,                   # Process every Nth frame
    "EMBEDDING_SIZE": 512,              # Embedding vector size
}
```

---

### Troubleshooting

**Face model download fails:**
```bash
# Manual download to ~/.insightface/models/
python -c "import insightface; insightface.model_zoo.get_model('buffalo_l', download=True, root='~/.insightface')"
```

**Redis connection error:**
```bash
# Ensure Redis is running
redis-cli ping  # Should return PONG
```

**WebSocket not connecting:**
- Ensure Daphne/ASGI server is running (not just `runserver`)
- Check Nginx WebSocket proxy configuration
- Verify Redis is running for channel layer

**OpenCV import error on Windows:**
```bash
pip install opencv-python==4.8.1.78
pip install opencv-contrib-python==4.8.1.78
```

**Permission denied for media files:**
```bash
chmod -R 755 /opt/smart_recognition/media
chown -R www-data:www-data /opt/smart_recognition/media
```
