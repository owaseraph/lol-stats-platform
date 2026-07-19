# Frontend

This folder contains the React + Vite client for the League of Legends stats platform.

## What it does

The frontend provides the user interface for:

- account registration and login
- Riot account linking and lookup
- dashboard stats and recent matches
- friend management and requests
- player search and profile pages
- head-to-head stat comparison

## Tech stack

- React 19
- Vite
- React Router
- Axios
- ESLint and Prettier

## Available scripts

From `package.json`:

- `npm run dev` - start the Vite development server
- `npm run build` - build the production bundle
- `npm run preview` - preview a production build locally
- `npm run lint` - run ESLint
- `npm run format` - format the codebase with Prettier

## App structure

The app is organized around feature folders under `src/features`:

- `auth/` - login and registration pages
- `dashboard/` - main landing page after sign in
- `friends/` - friends list, search, and pending requests
- `comparison/` - compare stats with another player
- `profile/` - user profile page
- `search/` - player search page

Shared app code lives in:

- `src/api/` - API client and endpoint helpers
- `src/context/AuthContext.jsx` - auth session state and token refresh flow
- `src/components/ProtectedRoute.jsx` - route guard for signed-in pages
- `src/layouts/AppLayout.jsx` - shared shell for authenticated pages

## Routes

The main routes are defined in `src/App.jsx`:

- `/login` - sign in
- `/register` - create an account
- `/` - dashboard
- `/search` - player search
- `/friends` - friends management
- `/compare` - stat comparison
- `/profile` - profile page

Protected routes are wrapped by `ProtectedRoute`, so users are redirected to login when they are not authenticated.

## Local setup

1. Install dependencies.
2. Make sure the backend is running locally.
3. Start the app:

```bash
npm run dev
```

By default, the frontend expects the backend API at `http://127.0.0.1:8000/api`.

## Notes

- Authentication state is restored from stored tokens on page load.
- API requests automatically attach the access token and attempt a refresh when a request returns `401`.
- The app uses React Router for navigation and separates UI by feature rather than by shared page components.
