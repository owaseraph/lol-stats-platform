import apiClient, { publicClient } from './client';

export function register({ username, email, password, passwordConfirm, displayName = '' }) {
  return publicClient
    .post('/accounts/register/', {
      username,
      email,
      password,
      password_confirm: passwordConfirm,
      display_name: displayName,
    })
    .then((res) => res.data);
}

export function login({ username, password }) {
  return publicClient
    .post('/auth/token/', { username, password })
    .then((res) => {
      localStorage.setItem('access_token', res.data.access);
      localStorage.setItem('refresh_token', res.data.refresh);
      return res.data;
    });
}

export function logout() {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
}

export function getMe() {
  return apiClient.get('/accounts/me/').then((res) => res.data);
}

/**
 * Partial update - only send the fields that changed. Returns the full
 * updated profile.
 */
export function updateProfile({ displayName, bio }) {
  const payload = {};
  if (displayName !== undefined) payload.display_name = displayName;
  if (bio !== undefined) payload.bio = bio;

  return apiClient.patch('/accounts/me/', payload).then((res) => res.data);
}

export function isLoggedIn() {
  return Boolean(localStorage.getItem('access_token'));
}