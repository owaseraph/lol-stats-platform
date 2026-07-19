# LOL Stats Platform

LOL Stats Platform is a full-stack League of Legends stats app with a Django REST API backend and a React + Vite frontend.

## What the app does

The app lets users:

- create an account and sign in
- link a Riot account to their profile
- view ranked data, match history, and recent stats
- search for other players
- manage friends and friend requests
- compare stats head to head with another user

## Project structure

- [backend/](backend/README.md) - Django REST API, authentication, Riot integration, and comparison endpoints
- [frontend/](frontend/README.md) - React client, routing, dashboards, and feature pages

## Quick start

1. Set up the backend using the instructions in [backend/README.md](backend/README.md).
2. Set up the frontend using the instructions in [frontend/README.md](frontend/README.md).
3. Run the backend API and the frontend development server.

## Environment variables

The backend expects at least:

- `SECRET_KEY`
- `RIOT_API_KEY`

The app is configured for local development with the frontend on `http://localhost:5173` and the backend API on `http://127.0.0.1:8000/api`.

## Notes

- The backend uses SQLite for local development.
- JWT authentication is used for protected API routes.
- The frontend restores auth state from stored tokens and refreshes access tokens automatically when needed.