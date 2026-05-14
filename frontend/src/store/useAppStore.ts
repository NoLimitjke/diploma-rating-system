import { create } from 'zustand';
import type { UploadedFile, ProcessingState, StudentCalculationResult, SortConfig, FilterConfig } from '../types';

interface AppState {
  gradesFile: UploadedFile | null;
  curriculumFile: UploadedFile | null;
  processingState: ProcessingState;
  results: StudentCalculationResult[];
  groupId: string | null;
  sortConfig: SortConfig;
  filterConfig: FilterConfig;
  currentPage: number;
  pageSize: number;

  setGradesFile: (file: UploadedFile | null) => void;
  setCurriculumFile: (file: UploadedFile | null) => void;
  setProcessingState: (state: ProcessingState) => void;
  setResults: (results: StudentCalculationResult[]) => void;
  setGroupId: (id: string | null) => void;
  setSortConfig: (config: SortConfig) => void;
  setFilterConfig: (config: Partial<FilterConfig>) => void;
  setCurrentPage: (page: number) => void;
  setPageSize: (size: number) => void;
  reset: () => void;
}

const initialProcessingState: ProcessingState = {
  status: 'idle',
  progress: 0,
  message: '',
};

const initialFilterConfig: FilterConfig = {
  search: '',
  qualified: null,
};

export const useAppStore = create<AppState>((set) => ({
  gradesFile: null,
  curriculumFile: null,
  processingState: initialProcessingState,
  results: [],
  groupId: null,
  sortConfig: { key: 'student_name', direction: 'asc' },
  filterConfig: initialFilterConfig,
  currentPage: 1,
  pageSize: 20,

  setGradesFile: (file) => set({ gradesFile: file }),
  setCurriculumFile: (file) => set({ curriculumFile: file }),
  setProcessingState: (state) => set({ processingState: state }),
  setResults: (results) => set({ results }),
  setGroupId: (id) => set({ groupId: id }),
  setSortConfig: (config) => set({ sortConfig: config, currentPage: 1 }),
  setFilterConfig: (config) => set((state) => ({
    filterConfig: { ...state.filterConfig, ...config },
    currentPage: 1,
  })),
  setCurrentPage: (page) => set({ currentPage: page }),
  setPageSize: (size) => set({ pageSize: size, currentPage: 1 }),
  reset: () => set({
    gradesFile: null,
    curriculumFile: null,
    processingState: initialProcessingState,
    results: [],
    groupId: null,
    sortConfig: { key: 'student_name', direction: 'asc' },
    filterConfig: initialFilterConfig,
    currentPage: 1,
  }),
}));