import { get, post } from './client';

export const analyzeApi = {
  listGroups: async (): Promise<{ groups: string[] }> => {
    return get('/api/groups');
  },

  listSemesters: async (groupName: string): Promise<{ group_name: string; semesters: number[] }> => {
    return get(`/api/groups/${encodeURIComponent(groupName)}/semesters`);
  },

  analyze: async (groupName: string, semesters: number[]) => {
    return post('/api/calculations/analyze', { group_name: groupName, semesters });
  },
};
