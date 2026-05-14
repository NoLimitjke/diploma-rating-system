export interface GradeDetail {
  discipline_name: string;
  grade: string | null;
  grade_display: string;
  control_type: string;
  semester: number | null;
}

export interface StudentResult {
  student_id: string;
  student_name: string;
  student_number: string;
  gpa: number | null;
  is_red_diploma_eligible: boolean;
  reason: string | null;
  grades: GradeDetail[];
}

export interface AnalyzeResponse {
  group_name: string;
  semesters: number[];
  total_students: number;
  red_count: number;
  students: StudentResult[];
}
