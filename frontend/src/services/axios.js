import axios from 'axios';
import { useAuthStore } from '@/stores/auth';
import router from '@/router';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_APP_ROOT_API || '/',
  headers: {
    'Content-Type': 'application/json',
  }
});


apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const isLogoutRequest = error.config?.url?.includes('logout');

    if (error.response && error.response.status === 401 && !isLogoutRequest) {
      const authStore = useAuthStore();
      authStore.logout();
      router.push('/login');
    }

    return Promise.reject(error);
  }
);


export default apiClient;
