"""Import manager - orchestrates saving parsed data to DB with upsert logic."""
import logging
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Group, Student, Discipline, StudentGrade, Faculty, Program, Curriculum, CurriculumDiscipline, ImportSession
from app.models.enums import GradeType, DegreeType, EducationForm
from app.repositories.student_repo import StudentRepository
from app.repositories.discipline_repo import DisciplineRepository
from app.repositories.grade_repo import GradeRepository
from app.repositories.import_repo import ImportRepository
from app.schemas.import_schemas import GroupSheetData, PlanData, Student as StudentSchema, StudentGrade as StudentGradeSchema
from app.services.excel_parser.normalization import normalize_grade, grade_to_numeric

logger = logging.getLogger(__name__)


class ImportManager:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.student_repo = StudentRepository(db)
        self.discipline_repo = DisciplineRepository(db)
        self.grade_repo = GradeRepository(db)
        self.import_repo = ImportRepository(db)

    async def save_group_sheet(self, data: GroupSheetData, import_session_id: str) -> dict:
        group = await self._get_or_create_group(data)

        student_count = 0
        grade_count = 0

        for idx, student_data in enumerate(data.students):
            student = await self._get_or_create_student(student_data, group, idx)
            for grade_data in student_data.grades:
                discipline = await self._get_or_create_discipline(grade_data)
                existing = await self.grade_repo.get_by_student_discipline_semester(
                    student.id, discipline.id, grade_data.semester
                )
                if existing is None:
                    grade_type = self._to_grade_type(grade_data.grade)
                    grade_value = grade_to_numeric(grade_data.grade)
                    grade = StudentGrade(
                        student_id=student.id,
                        discipline_id=discipline.id,
                        import_session_id=import_session_id,
                        grade=grade_type,
                        grade_value=grade_value,
                        semester=grade_data.semester,
                    )
                    self.db.add(grade)
                    grade_count += 1
            student_count += 1

        await self.db.flush()
        return {"student_count": student_count, "grade_count": grade_count}

    async def save_plan(self, data: PlanData, import_session_id: str) -> dict:
        curriculum = await self._save_curriculum_metadata(data)
        all_disciplines = (
            data.mandatory_disciplines +
            data.practices +
            data.final_exams
        )

        disc_count = 0
        created_ids = []
        seen_names = set()
        for disc in all_disciplines:
            if disc.name_discipline in seen_names:
                continue
            seen_names.add(disc.name_discipline)

            semester_int = int(disc.semester) if disc.semester.isdigit() else None
            discipline = Discipline(
                name=disc.name_discipline,
                code=disc.code_discipline,
                department=disc.department,
                semester=semester_int,
            )
            self.db.add(discipline)
            disc_count += 1
            created_ids.append(discipline)

        await self.db.flush()

        if curriculum and created_ids:
            for d in created_ids:
                link = CurriculumDiscipline(curriculum_id=curriculum.id, discipline_id=d.id)
                self.db.add(link)
            await self.db.flush()

        return {"discipline_count": disc_count}

    async def _save_curriculum_metadata(self, data: PlanData) -> Optional[Curriculum]:
        if not data.field_of_study and not data.faculty:
            return None

        faculty_code = (data.faculty or "IMP")[:10]
        result = await self.db.execute(select(Faculty).where(Faculty.code == faculty_code))
        faculty = result.scalars().first()
        if not faculty:
            faculty = Faculty(name=data.faculty or "Imported Faculty", code=faculty_code)
            self.db.add(faculty)
            await self.db.flush()

        program_code = (data.field_of_study or data.faculty or "PRG")[:20]
        result = await self.db.execute(select(Program).where(Program.code == program_code))
        program = result.scalars().first()
        if not program:
            degree_map = {"бакалавриат": DegreeType.BACHELOR, "магистратура": DegreeType.MASTER,
                          "специалитет": DegreeType.SPECIALIST}
            degree = degree_map.get(data.level_of_higher_education, DegreeType.BACHELOR)
            program = Program(
                name=data.field_of_study or "Imported Program",
                code=program_code,
                degree_type=degree,
                faculty_id=faculty.id,
            )
            self.db.add(program)
            await self.db.flush()

        form_map = {"очная": EducationForm.FULL_TIME, "заочная": EducationForm.PART_TIME,
                    "очно-заочная": EducationForm.EVENING}
        education_form = form_map.get(data.model_of_study, EducationForm.FULL_TIME)

        curriculum = Curriculum(
            name=data.field_of_study or "Imported Curriculum",
            code=program_code,
            program_id=program.id,
            education_form=education_form,
            enrollment_year=2024,
            duration_of_study=data.duration_of_study,
            department=data.department,
            program_profile=data.program_profile,
            field_of_study=data.field_of_study,
        )
        self.db.add(curriculum)
        await self.db.flush()
        return curriculum

    async def _get_or_create_group(self, data: GroupSheetData) -> Group:
        result = await self.db.execute(
            select(Group).where(Group.name == data.group_name)
        )
        group = result.scalar_one_or_none()
        if group is None:
            faculty_code = (data.faculty or "IMP")[:10]
            result = await self.db.execute(
                select(Faculty).where(Faculty.code == faculty_code)
            )
            faculty = result.scalars().first()
            if faculty is None:
                faculty = Faculty(
                    name=data.faculty or "Imported Faculty",
                    code=faculty_code,
                )
                self.db.add(faculty)
                await self.db.flush()

            program_code = data.group_name[:20]
            result = await self.db.execute(
                select(Program).where(Program.code == program_code)
            )
            program = result.scalars().first()
            if program is None:
                program = Program(
                    name=f"Program {data.group_name}",
                    code=program_code,
                    degree_type=DegreeType.BACHELOR,
                    faculty_id=faculty.id,
                )
                self.db.add(program)
                await self.db.flush()

            course_int = int(data.course) if data.course.isdigit() else 2024
            group = Group(name=data.group_name, program_id=program.id, enrollment_year=course_int)
            self.db.add(group)
            await self.db.flush()
        return group

    async def _get_or_create_student(
        self, student_data: StudentSchema, group: Group, idx: int
    ) -> Student:
        result = await self.db.execute(
            select(Student).where(
                Student.full_name == student_data.full_name,
                Student.group_id == group.id
            )
        )
        student = result.scalars().first()
        if student is None:
            student = Student(
                full_name=student_data.full_name,
                student_number=f"IMP-{group.id[:8]}-{idx + 1}",
                group_id=group.id,
            )
            self.db.add(student)
            await self.db.flush()
        return student

    async def _get_or_create_discipline(self, grade_data: StudentGradeSchema) -> Discipline:
        result = await self.db.execute(
            select(Discipline).where(Discipline.name == grade_data.discipline_name)
        )
        discipline = result.scalars().first()
        if discipline is None:
            discipline = Discipline(
                name=grade_data.discipline_name,
            )
            self.db.add(discipline)
            await self.db.flush()
        return discipline

    def _to_grade_type(self, grade_str: str) -> GradeType:
        normalized = normalize_grade(grade_str)
        mapping = {
            "отл": GradeType.EXCELLENT,
            "хор": GradeType.GOOD,
            "уд": GradeType.SATISFACTORY,
            "зчт": GradeType.PASS,
        }
        return mapping.get(normalized, GradeType.NOT_DEFINED)
