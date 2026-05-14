import axios, { AxiosError } from 'axios';
import type { AxiosRequestConfig } from 'axios';
import type { ApiError } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
});

apiClient.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError<ApiError>) => {
    if (error.response) {
      const apiError: Record<string, unknown> = {
        message: error.response.data?.message || 'An error occurred',
        code: error.code,
        details: error.response.data,
      };
      return Promise.reject(apiError);
    } else if (error.request) {
      return Promise.reject({
        message: 'Network error - please check your connection',
        code: 'NETWORK_ERROR',
      });
    }
    return Promise.reject({
      message: error.message || 'Unknown error occurred',
      code: 'UNKNOWN',
    });
  }
);

export const get = <T>(url: string, config?: AxiosRequestConfig) =>
  apiClient.get<T>(url, config).then((res) => res.data);

export const post = <T>(url: string, data?: unknown, config?: AxiosRequestConfig) =>
  apiClient.post<T>(url, data, config).then((res) => res.data);

export const postFormData = <T>(url: string, formData: FormData, config?: AxiosRequestConfig) =>
  apiClient.post<T>(url, formData, config).then((res) => res.data);

export const del = <T>(url: string, config?: AxiosRequestConfig) =>
  apiClient.delete<T>(url, config).then((res) => res.data);

export default apiClient;