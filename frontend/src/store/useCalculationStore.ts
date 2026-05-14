import { create } from 'zustand';
import type { StudentResult } from '../types/analyze';

interface CalculationState {
  groups: string[];
  selectedGroup: string | null;
  availableSemesters: number[];
  selectedSemesters: number[];
  results: StudentResult[];
  isLoading: boolean;
  error: string | null;

  setGroups: (groups: string[]) => void;
  setSelectedGroup: (group: string | null) => void;
  setAvailableSemesters: (semesters: number[]) => void;
  setSelectedSemesters: (semesters: number[]) => void;
  toggleSemester: (sem: number) => void;
  selectAllSemesters: () => void;
  setResults: (results: StudentResult[]) => void;
  setIsLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

export const useCalculationStore = create<CalculationState>((set, get) => ({
  groups: [],
  selectedGroup: null,
  availableSemesters: [],
  selectedSemesters: [],
  results: [],
  isLoading: false,
  error: null,

  setGroups: (groups) => set({ groups }),
  setSelectedGroup: (group) => set({ selectedGroup: group, results: [], error: null }),
  setAvailableSemesters: (semesters) => set({ availableSemesters: semesters, selectedSemesters: [...semesters] }),
  setSelectedSemesters: (semesters) => set({ selectedSemesters: semesters }),

  toggleSemester: (sem) => {
    const current = get().selectedSemesters;
    if (current.includes(sem)) {
      set({ selectedSemesters: current.filter((s) => s !== sem) });
    } else {
      set({ selectedSemesters: [...current, sem].sort() });
    }
  },

  selectAllSemesters: () => {
    set({ selectedSemesters: [...get().availableSemesters] });
  },

  setResults: (results) => set({ results }),
  setIsLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
  reset: () =>
    set({
      selectedGroup: null,
      availableSemesters: [],
      selectedSemesters: [],
      results: [],
      isLoading: false,
      error: null,
    }),
}));
