# Quiz Master - Multi-User Quiz Platform

A comprehensive quiz management system built with Flask backend and Vue.js frontend, featuring role-based authentication, real-time quiz taking, and background job processing.

## Features

### Core Functionality
- **Multi-User System**: Admin and regular user roles with different permissions
- **Subject & Chapter Management**: Hierarchical organization of quiz content
- **Quiz Creation & Management**: Create timed quizzes with multiple-choice questions
- **Real-Time Quiz Taking**: Timer-based quiz attempts with automatic submission
- **Score Tracking**: Comprehensive performance analytics and history
- **Background Jobs**: Automated reminders, reports, and data exports

### Admin Features
- Complete CRUD operations for subjects, chapters, quizzes, and questions
- User management and analytics dashboard
- CSV data export functionality
- Performance monitoring and reporting

### User Features
- Browse and attempt available quizzes
- Real-time timer during quiz attempts
- Personal score history and analytics
- Performance tracking across subjects

### Technical Features
- **Authentication**: Flask-Login with session management
- **Database**: SQLite with SQLAlchemy ORM
- **Caching**: Redis for improved performance
- **Background Jobs**: Celery for scheduled tasks
- **Responsive Design**: Bootstrap-based UI that works on all devices

## Technology Stack

### Backend
- **Flask**: Web framework
- **SQLAlchemy**: Database ORM
- **Flask-Login**: Authentication management
- **Redis**: Caching and message broker
- **Celery**: Background task processing

### Frontend
- **Vue.js 3**: Progressive JavaScript framework
- **Vue Router**: Client-side routing
- **Axios**: HTTP client
- **Bootstrap 5**: CSS framework
- **Font Awesome**: Icons

## Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- Redis server

### Backend Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Start Redis server:
```bash
redis-server
```

3. Initialize the database and start Flask app:
```bash
python app.py
```

4. Start Celery worker (in a separate terminal):
```bash
celery -A celery_app worker --loglevel=info
```

5. Start Celery beat scheduler (in another terminal):
```bash
celery -A celery_app beat --loglevel=info
```

### Frontend Setup

1. Install dependencies:
```bash
npm install
```

2. Start development server:
```bash
npm run dev
```

## Default Admin Credentials

- **Username**: admin
- **Password**: admin123

## API Endpoints

### Authentication
- `POST /api/register` - User registration
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `GET /api/current-user` - Get current user info

### Subjects
- `GET /api/subjects` - List all subjects
- `POST /api/subjects` - Create new subject (Admin only)
- `PUT /api/subjects/<id>` - Update subject (Admin only)
- `DELETE /api/subjects/<id>` - Delete subject (Admin only)

### Chapters
- `GET /api/subjects/<id>/chapters` - List chapters for subject
- `POST /api/subjects/<id>/chapters` - Create new chapter (Admin only)

### Quizzes
- `GET /api/chapters/<id>/quizzes` - List quizzes for chapter
- `POST /api/chapters/<id>/quizzes` - Create new quiz (Admin only)

### Questions
- `GET /api/quizzes/<id>/questions` - List questions for quiz
- `POST /api/quizzes/<id>/questions` - Add question to quiz (Admin only)

### Quiz Attempts
- `POST /api/quizzes/<id>/attempt` - Submit quiz attempt
- `GET /api/my-scores` - Get user's quiz scores

### Analytics
- `GET /api/dashboard-stats` - Get dashboard statistics

## Background Jobs

### Scheduled Jobs
1. **Daily Reminders** (6 PM daily): Sends reminders to inactive users
2. **Monthly Reports** (1st of each month, 9 AM): Generates and sends monthly activity reports

### User-Triggered Jobs
1. **CSV Export**: Export quiz data in CSV format
2. **Report Generation**: Generate detailed performance reports

## Database Schema

### Core Tables
- **users**: User accounts and profiles
- **subjects**: Quiz subjects/categories
- **chapters**: Subject subdivisions
- **quizzes**: Individual quiz instances
- **questions**: Quiz questions with multiple choice options
- **scores**: Quiz attempt results and scores

### Relationships
- Subject → Chapters (One-to-Many)
- Chapter → Quizzes (One-to-Many)
- Quiz → Questions (One-to-Many)
- Quiz → Scores (One-to-Many)
- User → Scores (One-to-Many)

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- Role-based access control
- CSRF protection
- Input validation and sanitization

## Performance Optimizations

- Redis caching for frequently accessed data
- Database query optimization
- Lazy loading of relationships
- Background processing for heavy tasks
- Responsive design for mobile optimization

## Development

### Running Tests
```bash
# Backend tests (to be implemented)
python -m pytest

# Frontend tests (to be implemented)
npm run test
```

### Building for Production
```bash
# Frontend build
npm run build

# Backend deployment
# Configure production settings in app.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please open an issue in the GitHub repository.