export type GradeType = 'excellent' | 'good' | 'satisfactory' | 'pass' | 'not_defined';

export type ImportState =
  | 'uploaded'
  | 'validating'
  | 'parsing'
  | 'matching'
  | 'calculating'
  | 'completed'
  | 'failed';

export type FileType = 'grades' | 'curriculum' | 'student_list';

export interface ImportSession {
  id: string;
  file_name: string;
  file_type: FileType;
  state: ImportState;
  error_count: number;
  processed_count: number;
  created_at: string;
  updated_at: string;
}

export interface ImportError {
  id: string;
  row: number | null;
  column: number | null;
  message: string;
  created_at: string;
}

export interface StudentCalculationResult {
  student_id: string;
  student_name: string;
  student_number: string;
  gpa: number | null;
  qualified: boolean;
  reasons: string[];
  state_exam_grade: GradeType | null;
  vkr_grade: GradeType | null;
}

export interface CurriculumInfo {
  field_of_study: string | null;
  program_profile: string | null;
  department: string | null;
  duration_of_study: string | null;
  education_form: string | null;
  degree: string | null;
}

export interface CalculationResultsResponse {
  group_id: string;
  group_name: string;
  total_students: number;
  qualified_count: number;
  results: StudentCalculationResult[];
  curriculum: CurriculumInfo | null;
}

export interface UploadedFile {
  id: string;
  name: string;
  size: number;
  type: FileType;
  status: 'uploading' | 'success' | 'error';
  progress: number;
  error?: string;
  groupName?: string;
}

export interface ProcessingState {
  status: 'idle' | 'uploading' | 'validating' | 'parsing' | 'calculating' | 'completed' | 'failed';
  progress: number;
  message: string;
  currentFile?: string;
}

export interface ApiError {
  message: string;
  code?: string;
  details?: Record<string, unknown>;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
}

export interface SortConfig {
  key: string;
  direction: 'asc' | 'desc';
}

export interface FilterConfig {
  search: string;
  qualified: boolean | null;
}

export type GradeDisplayMap = {
  [key in GradeType]: string;
};

export const GRADE_DISPLAY_MAP: GradeDisplayMap = {
  excellent: 'Отлично',
  good: 'Хорошо',
  satisfactory: 'Удовлетворительно',
  pass: 'Зачёт',
  not_defined: 'Н/Д',
};

export const GRADE_VALUE_MAP: { [key: string]: number } = {
  excellent: 5,
  good: 4,
  satisfactory: 3,
};