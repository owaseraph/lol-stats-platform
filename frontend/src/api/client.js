import axios from 'axios';

const BASE_URL = 'http://127.0.0.1:8000/api';

// Plain axios instance for calls that should NOT trigger auth logic
// (e.g. the login/register/refresh calls themselves).
export const publicClient = axios.create({ baseURL: BASE_URL });

// The main client every feature should import and use. Automatically
// attaches the access token and refreshes it on expiry.
const apiClient = axios.create({ baseURL: BASE_URL });

// --- Attach the access token to every outgoing request ---
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// --- Refresh the access token automatically on a 401 ---
// Tracks in-flight refresh so multiple failed requests don't each trigger
// their own refresh call at the same time.
let refreshPromise = null;

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    const is401 = error.response && error.response.status === 401;
    const alreadyRetried = originalRequest._retry;

    if (!is401 || alreadyRetried) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      // No refresh token available - nothing we can do, force logout.
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
      return Promise.reject(error);
    }

    try {
      if (!refreshPromise) {
        refreshPromise = publicClient
          .post('/auth/token/refresh/', { refresh: refreshToken })
          .then((res) => res.data.access)
          .finally(() => {
            refreshPromise = null;
          });
      }

      const newAccessToken = await refreshPromise;
      localStorage.setItem('access_token', newAccessToken);

      originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
      return apiClient(originalRequest);
    } catch (refreshError) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      window.location.href = '/login';
      return Promise.reject(refreshError);
    }
  }
);

export default apiClient;