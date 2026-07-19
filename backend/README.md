# Backend

This folder contains the Django REST API for the League of Legends stats platform.

## What it does

The backend handles:

- user registration, authentication, and profile data
- Riot account linking and sync
- friend requests and friend lists
- match history, ranked data, and stat comparisons

## Project structure

- `manage.py` - Django entry point
- `config/` - project settings and root URL routing
- `accounts/` - user auth, profiles, and friendship features
- `riot_integration/` - Riot API client, account lookup, and sync logic
- `stats/` - stat aggregation and comparison endpoints
- `core/` - shared app pieces used across the project

## API overview

The main routes are wired through `config/urls.py`:

- `api/auth/token/` and `api/auth/token/refresh/` - JWT auth
- `api/accounts/` - register, current user, search, and friends
- `api/riot/` - Riot account lookup, ranked data, match history, sync, and live player search
- `api/stats/compare/<user_id>/` - stat comparison for a user

## Local setup

1. Create and activate a Python environment.
2. Install the backend requirements from `requirements/dev.txt`.
3. Add a `.env` file with the expected secrets, including:
   - `SECRET_KEY`
   - `RIOT_API_KEY`
4. Run database migrations:

```bash
python manage.py migrate
```

5. Start the development server:

```bash
python manage.py runserver
```

## Notes

- The backend uses SQLite for local development.
- CORS is configured for the frontend running at `http://localhost:5173`.
- JWT authentication is used for protected API routes.