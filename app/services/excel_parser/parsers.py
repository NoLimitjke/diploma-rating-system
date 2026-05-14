"""Parsers for Excel files using pandas."""
import io
import re
from typing import Dict, List, Union
import pandas as pd
from app.schemas.import_schemas import DisciplineCode, StudentGrade, Student, GroupSheetData, PlanDiscipline, PlanData


class GroupExcelParser:
    def __init__(self, file: Union[str, io.BytesIO]):
        if isinstance(file, str):
            self.df = pd.read_excel(file, header=None)
        else:
            self.df = pd.read_excel(file, header=None)
        self.df = self.df.fillna("")

    def extract_metadata(self) -> dict:
        for idx, row in self.df.iterrows():
            row_str = " ".join([str(x) for x in row if x])
            if "Факультет:" in row_str:
                return {
                    "faculty": re.search(r'Факультет:\s*([А-Яа-яA-Za-z0-9-]+)', row_str).group(1).strip() if re.search(r'Факультет:\s*([А-Яа-яA-Za-z0-9-]+)', row_str) else "",
                    "course": re.search(r'Курс:\s*(\d+)', row_str).group(1).strip() if re.search(r'Курс:\s*(\d+)', row_str) else "",
                    "semester": re.search(r'Семестр:\s*(\d+)', row_str).group(1).strip() if re.search(r'Семестр:\s*(\d+)', row_str) else "",
                    "group_name": re.search(r'Группа:\s*([А-Яа-яA-Za-z0-9-]+)', row_str).group(1).strip() if re.search(r'Группа:\s*([А-Яа-яA-Za-z0-9-]+)', row_str) else ""
                }
        return {}

    def extract_disciplines_map(self) -> Dict[str, DisciplineCode]:
        disc_map = {}
        start_idx = self.df[self.df.apply(lambda r: 'Контрольное мероприятие' in str(r.values), axis=1)].index

        for start in start_idx:
            for i in range(start + 1, len(self.df)):
                row = self.df.iloc[i].values
                disc_id = str(row[1]).strip()
                disc_raw_name = str(row[2]).strip()

                if not disc_id.isdigit():
                    break

                parts = disc_raw_name.split(' ', 1)
                control_type = parts[0] if len(parts) > 0 else ""
                name = parts[1] if len(parts) > 1 else ""

                disc_map[disc_id] = DisciplineCode(id=disc_id, name=name, control_type=control_type)
        return disc_map

    def extract_students_and_grades(self, disc_map: Dict[str, DisciplineCode], semester: str = "") -> List[Student]:
        semester_int = int(semester) if semester.isdigit() else None
        students = []
        matching_rows = self.df[self.df.apply(lambda r: 'Фамилия И.О.' in str(r.values) or 'Фамилия И.О. студента' in str(r.values), axis=1)].index
        if len(matching_rows) == 0:
            return students
        header_row_idx = matching_rows[0]

        header_row = self.df.iloc[header_row_idx].values
        col_to_disc = {}
        for col_idx, val in enumerate(header_row):
            val_str = str(val).strip()
            if val_str.isdigit() and val_str in disc_map:
                col_to_disc[col_idx] = val_str

        for i in range(header_row_idx + 1, len(self.df)):
            row = self.df.iloc[i].values
            student_name = str(row[2]).strip()

            if not student_name or str(row[1]).strip() == 'Контрольное мероприятие':
                break

            grades = []
            for col_idx, disc_id in col_to_disc.items():
                raw_grade = str(row[col_idx]).strip()
                if raw_grade:
                    final_grade = raw_grade.split(',')[-1].strip()
                    discipline = disc_map[disc_id]
                    grades.append(StudentGrade(
                        discipline_name=discipline.name,
                        control_type=discipline.control_type,
                        grade=final_grade,
                        semester=semester_int,
                    ))

            students.append(Student(full_name=student_name, grades=grades))

        return students

    def parse(self) -> GroupSheetData:
        meta = self.extract_metadata()
        disc_map = self.extract_disciplines_map()
        semester = meta.get('semester', '')
        students = self.extract_students_and_grades(disc_map, semester)

        return GroupSheetData(
            faculty=meta.get('faculty', ''),
            course=meta.get('course', ''),
            semester=semester,
            group_name=meta.get('group_name', ''),
            students=students
        )


class PlanExcelParser:
    def __init__(self, file: Union[str, io.BytesIO]):
        if isinstance(file, str):
            self.sheets = pd.read_excel(file, sheet_name=None, header=None)
        else:
            self.sheets = pd.read_excel(file, sheet_name=None, header=None)

    def parse_title_sheet(self) -> dict:
        df = self.sheets.get('Титул_очн', pd.DataFrame())
        df = df.fillna("")

        for r_idx, row in df.iterrows():
            keys_cell = str(row.iloc[0]).strip()
            if "Уровень высшего образования" not in keys_cell:
                continue

            values_cell = ""
            for col_idx in range(1, len(row)):
                val = str(row.iloc[col_idx]).strip()
                if val:
                    values_cell = val
                    break

            if not values_cell:
                return {}

            raw_keys = [k.strip().rstrip(':').strip() for k in keys_cell.split('\n') if k.strip()]
            raw_vals = [v.strip() for v in values_cell.split('\n') if v.strip()]

            result = {}
            for rk, rv in zip(raw_keys, raw_vals):
                if "Уровень высшего образования" in rk:
                    result["level_of_higher_education"] = rv
                elif rk == "Квалификация":
                    result["qualification"] = rv
                elif "Форма обучения" in rk:
                    result["model_of_study"] = rv
                elif "Срок обучения" in rk:
                    result["duration_of_study"] = rv
                elif rk == "Факультет":
                    result["faculty"] = rv
                elif rk == "Кафедра":
                    result["department"] = rv
                elif "Направление подготовки" in rk or rk == "Специальность":
                    result["field_of_study"] = rv
                elif "Профиль программы" in rk or "Специализация" in rk:
                    result["program_profile"] = rv
            return result

        return {}

    def _get_disciplines_df(self) -> pd.DataFrame:
        for name in ['Дисциплины', 'План']:
            if name in self.sheets:
                return self.sheets[name].fillna("")
        return pd.DataFrame()

    def parse_disciplines_sheet(self) -> tuple[List[PlanDiscipline], List[PlanDiscipline], List[PlanDiscipline]]:
        df = self._get_disciplines_df()

        mandatory = []
        practices = []
        exams = []

        current_block = None

        CONTROL_COLS = {
            3: "Экзамен",
            4: "Диф.зачет",
            5: "Зачет",
            6: "Курсовой проект",
            7: "Курсовая работа"
        }

        for idx, row in df.iterrows():
            row_vals = [str(x).strip() for x in row.values]
            joined_row = "".join(row_vals)

            if "Базовая часть (обязательная)" in joined_row or "Вариативная часть (обязательная)" in joined_row:
                current_block = "MANDATORY"
                continue
            elif "Блок 2 (Б2). Практики" in joined_row:
                current_block = "PRACTICES"
                continue
            elif "Блок 3 (Б3)" in joined_row:
                current_block = "FINAL"
                continue
            elif "Факультативные дисциплины" in joined_row:
                current_block = "IGNORE"
                continue

            code = row_vals[1] if len(row_vals) > 1 else ""
            if current_block in ["MANDATORY", "PRACTICES", "FINAL"] and code and re.match(r'^[БВФ]\d?\.', code):
                dept = row_vals[0] if len(row_vals) > 0 else ""
                name = row_vals[2] if len(row_vals) > 2 else ""

                has_control = False
                for col_idx, control_name in CONTROL_COLS.items():
                    semesters = row_vals[col_idx] if col_idx < len(row_vals) else ""
                    if semesters:
                        has_control = True
                        for sem in str(semesters).split(','):
                            sem = sem.strip()
                            if not sem:
                                continue

                            disc = PlanDiscipline(
                                department=dept,
                                code_discipline=code,
                                name_discipline=name,
                                control_type=control_name,
                                semester=sem
                            )

                            if current_block == "MANDATORY":
                                mandatory.append(disc)
                            elif current_block == "PRACTICES":
                                practices.append(disc)
                            elif current_block == "FINAL":
                                exams.append(disc)

                if not has_control:
                    disc = PlanDiscipline(
                        department=dept,
                        code_discipline=code,
                        name_discipline=name,
                        control_type="",
                        semester=""
                    )
                    if current_block == "MANDATORY":
                        mandatory.append(disc)
                    elif current_block == "PRACTICES":
                        practices.append(disc)
                    elif current_block == "FINAL":
                        exams.append(disc)

        return mandatory, practices, exams

    def parse(self) -> PlanData:
        info = self.parse_title_sheet()
        mandatory, practices, exams = self.parse_disciplines_sheet()

        return PlanData(
            level_of_higher_education=info.get("level_of_higher_education"),
            qualification=info.get("qualification"),
            model_of_study=info.get("model_of_study"),
            duration_of_study=info.get("duration_of_study"),
            faculty=info.get("faculty"),
            department=info.get("department"),
            field_of_study=info.get("field_of_study"),
            program_profile=info.get("program_profile"),
            mandatory_disciplines=mandatory,
            practices=practices,
            final_exams=exams
        )
