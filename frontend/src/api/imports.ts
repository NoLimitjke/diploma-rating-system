import { get, post, postFormData } from './client';
import type { ImportSession, ImportError, CalculationResultsResponse } from '../types';

export interface UploadResponse {
  id: string;
  file_name: string;
  file_type: string;
  state: string;
  message: string;
  group_name?: string;
}

export const importApi = {
  uploadFile: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    return postFormData<UploadResponse>('/imports/upload', formData);
  },

  listImports: async (skip = 0, limit = 20): Promise<{ total: number; items: ImportSession[] }> => {
    return get(`/imports?skip=${skip}&limit=${limit}`);
  },

  getImport: async (id: string): Promise<ImportSession> => {
    return get(`/imports/${id}`);
  },

  getImportErrors: async (id: string): Promise<{ import_id: string; total_errors: number; errors: ImportError[] }> => {
    return get(`/imports/${id}/errors`);
  },
};

export const calculationApi = {
  runCalculation: async (groupId: string, importSessionId?: string): Promise<{ group_id: string; message: string }> => {
    const url = importSessionId
      ? `/calculations/run/${groupId}?import_session_id=${importSessionId}`
      : `/calculations/run/${groupId}`;
    return post(url);
  },

  getResults: async (groupId: string): Promise<CalculationResultsResponse> => {
    return get(`/calculations/results/${groupId}`);
  },
};

export const exportApi = {
  downloadReport: async (groupId: string): Promise<Blob> => {
    const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/exports/red-diploma/${groupId}`, {
      method: 'GET',
    });
    if (!response.ok) {
      throw new Error('Failed to download report');
    }
    return response.blob();
  },
};

export const studentApi = {
  list: async (groupId?: string, skip = 0, limit = 20): Promise<{ total: number; items: unknown[] }> => {
    const params = new URLSearchParams({ skip: skip.toString(), limit: limit.toString() });
    if (groupId) params.append('group_id', groupId);
    return get(`/students?${params}`);
  },

  get: async (id: string): Promise<unknown> => {
    return get(`/students/${id}`);
  },
};

export const systemApi = {
  health: async (): Promise<{ status: string; timestamp: string; service: string }> => {
    return get('/health');
  },
};