# Arguru Tournament Manager

A Django application for managing soccer tournament matches, players, and generating reports.

## Setup

### Initial Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install django

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load demo data
python manage.py loaddata core/fixtures/seed.json
```

### Using Makefile (Optional)
```bash
make migrate          # Apply migrations
make seed            # Load demo data
make reset           # Flush database and reload seed data
make runserver       # Start development server
make superuser       # Create a new superuser
```

### Manual Commands
```bash
# Apply migrations
python manage.py migrate

# Load demo fixture
python manage.py loaddata core/fixtures/seed.json

# Run development server
python manage.py runserver localhost:8000

# Create superuser for admin access
python manage.py createsuperuser

# Flush database (WARNING: deletes all data)
python manage.py flush

# Reset database (flush + reload seed)
python manage.py flush --no-input && python manage.py loaddata core/fixtures/seed.json
```

## Demo Data

The fixture includes:
- **6 Teams**: Arguru United, Purdue Panthers, West Lafayette FC, River City Rovers, Boilermakers SC, Campus Athletic
- **24 Players**: 4 players per team with various positions (GK, DF, MF, FW)
- **4 Matches**: Scheduled matches between teams with scores
- **12 Goals**: Goals recorded across all matches

Load with: `python manage.py loaddata core/fixtures/seed.json`

## Features

- **Match Management**: Create, edit, delete, and view matches
- **Player Management**: Track players by team, position, and nationality
- **Goal Tracking**: Record goals with minute, player, and scoring team
- **Reporting**: Filter matches by date range and team, view summary statistics
- **Admin Interface**: Full Django admin integration for data management

## URLs

- `/` - Home page
- `/matches/` - List all matches
- `/matches/new/` - Create new match
- `/matches/<id>/` - View match details
- `/matches/<id>/edit/` - Edit match
- `/matches/<id>/delete/` - Delete match
- `/goals/new/<match_id>/` - Add goal to match
- `/report/` - Tournament report with filters
- `/admin/` - Django admin panel

## Database

SQLite database is stored in `db.sqlite3`. To reset:
```bash
rm db.sqlite3
python manage.py migrate
python manage.py loaddata core/fixtures/seed.json
```

## Testing

1. Load demo data: `python manage.py loaddata core/fixtures/seed.json`
2. Start server: `python manage.py runserver localhost:8000`
3. Visit `http://localhost:8000/matches/` to see 4 matches
4. Click a match to view goals
5. Visit `http://localhost:8000/report/` to test filtering:
   - Filter by team (e.g., "Arguru United")
   - Filter by date range
   - See summary: matches count, total goals, average goals per match
6. Add/remove goals and rerun report to verify live updates

