"""SQLAlchemy database entities."""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    String,
    Integer,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .enums import ImportState, GradeType, FileType, DegreeType, EducationForm
from ..core.database import Base


def generate_uuid() -> str:
    """Generate UUID string."""
    return str(uuid.uuid4())


class Faculty(Base):
    """Faculty entity."""
    __tablename__ = "faculties"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    programs: Mapped[list["Program"]] = relationship(back_populates="faculty", cascade="all, delete-orphan")


class Program(Base):
    """Educational program entity."""
    __tablename__ = "programs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    degree_type: Mapped[DegreeType] = mapped_column(SQLEnum(DegreeType), nullable=False)
    faculty_id: Mapped[str] = mapped_column(String(36), ForeignKey("faculties.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    faculty: Mapped["Faculty"] = relationship(back_populates="programs")
    groups: Mapped[list["Group"]] = relationship(back_populates="program", cascade="all, delete-orphan")
    curricula: Mapped[list["Curriculum"]] = relationship(back_populates="program", cascade="all, delete-orphan")


class Curriculum(Base):
    """Curriculum entity."""
    __tablename__ = "curricula"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    program_id: Mapped[str] = mapped_column(String(36), ForeignKey("programs.id"), nullable=False)
    education_form: Mapped[EducationForm] = mapped_column(SQLEnum(EducationForm), nullable=False)
    enrollment_year: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_of_study: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    department: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    program_profile: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    field_of_study: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    program: Mapped["Program"] = relationship(back_populates="curricula")
    disciplines: Mapped[list["CurriculumDiscipline"]] = relationship(back_populates="curriculum", cascade="all, delete-orphan")


class Group(Base):
    """Student group entity."""
    __tablename__ = "groups"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    program_id: Mapped[str] = mapped_column(String(36), ForeignKey("programs.id"), nullable=False)
    enrollment_year: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    program: Mapped["Program"] = relationship(back_populates="groups")
    students: Mapped[list["Student"]] = relationship(back_populates="group", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_groups_name_program", "name", "program_id"),)


class Student(Base):
    """Student entity."""
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    student_number: Mapped[str] = mapped_column(String(50), nullable=False)
    group_id: Mapped[str] = mapped_column(String(36), ForeignKey("groups.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    group: Mapped["Group"] = relationship(back_populates="students")
    grades: Mapped[list["StudentGrade"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    calculations: Mapped[list["CalculationResult"]] = relationship(back_populates="student", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_students_number_group", "student_number", "group_id"),)


class Discipline(Base):
    """Discipline entity."""
    __tablename__ = "disciplines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=True)
    department: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    semester: Mapped[int] = mapped_column(Integer, nullable=True)
    is_elective: Mapped[bool] = mapped_column(Boolean, default=False)
    is_optional: Mapped[bool] = mapped_column(Boolean, default=False)
    is_state_exam: Mapped[bool] = mapped_column(Boolean, default=False)
    is_vkr: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    curriculum_disciplines: Mapped[list["CurriculumDiscipline"]] = relationship(back_populates="discipline")
    grades: Mapped[list["StudentGrade"]] = relationship(back_populates="discipline")

    __table_args__ = (Index("ix_disciplines_name", "name"),)


class CurriculumDiscipline(Base):
    """Curriculum-Discipline association."""
    __tablename__ = "curriculum_disciplines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    curriculum_id: Mapped[str] = mapped_column(String(36), ForeignKey("curricula.id"), nullable=False)
    discipline_id: Mapped[str] = mapped_column(String(36), ForeignKey("disciplines.id"), nullable=False)
    workload_lecture: Mapped[int] = mapped_column(Integer, nullable=True)
    workload_practice: Mapped[int] = mapped_column(Integer, nullable=True)
    workload_lab: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    curriculum: Mapped["Curriculum"] = relationship(back_populates="disciplines")
    discipline: Mapped["Discipline"] = relationship(back_populates="curriculum_disciplines")


class StudentGrade(Base):
    """Student grade entity."""
    __tablename__ = "student_grades"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("students.id"), nullable=False)
    discipline_id: Mapped[str] = mapped_column(String(36), ForeignKey("disciplines.id"), nullable=False)
    import_session_id: Mapped[str] = mapped_column(String(36), ForeignKey("import_sessions.id"), nullable=True)
    grade: Mapped[GradeType] = mapped_column(SQLEnum(GradeType), nullable=False)
    grade_value: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    semester: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    student: Mapped["Student"] = relationship(back_populates="grades")
    discipline: Mapped["Discipline"] = relationship(back_populates="grades")
    import_session: Mapped[Optional["ImportSession"]] = relationship(back_populates="grades")

    __table_args__ = (Index("ix_student_grades_student_discipline", "student_id", "discipline_id"),)


class ImportSession(Base):
    """Import session entity."""
    __tablename__ = "import_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[FileType] = mapped_column(SQLEnum(FileType), nullable=False)
    state: Mapped[ImportState] = mapped_column(SQLEnum(ImportState), default=ImportState.UPLOADED)
    error_count: Mapped[int] = mapped_column(Integer, default=0)
    processed_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    errors: Mapped[list["ImportError"]] = relationship(back_populates="import_session", cascade="all, delete-orphan")
    snapshots: Mapped[list["ParsedSnapshot"]] = relationship(back_populates="import_session", cascade="all, delete-orphan")
    grades: Mapped[list["StudentGrade"]] = relationship(back_populates="import_session")


class ImportError(Base):
    """Import error entity."""
    __tablename__ = "import_errors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    import_session_id: Mapped[str] = mapped_column(String(36), ForeignKey("import_sessions.id"), nullable=False)
    row: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    column: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    import_session: Mapped["ImportSession"] = relationship(back_populates="errors")


class ParsedSnapshot(Base):
    """Parsed data snapshot."""
    __tablename__ = "parsed_snapshots"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    import_session_id: Mapped[str] = mapped_column(String(36), ForeignKey("import_sessions.id"), nullable=False)
    raw_data: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    import_session: Mapped["ImportSession"] = relationship(back_populates="snapshots")


class CalculationResult(Base):
    """Diploma calculation result."""
    __tablename__ = "calculation_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("students.id"), nullable=False)
    gpa: Mapped[float] = mapped_column(Float, nullable=False)
    qualified: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reasons: Mapped[str] = mapped_column(Text, nullable=False)
    state_exam_grade: Mapped[Optional[GradeType]] = mapped_column(SQLEnum(GradeType), nullable=True)
    vkr_grade: Mapped[Optional[GradeType]] = mapped_column(SQLEnum(GradeType), nullable=True)
    calculated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    student: Mapped["Student"] = relationship(back_populates="calculations")

    __table_args__ = (Index("ix_calculation_results_student", "student_id"),)


class AuditLog(Base):
    """Audit log entity."""
    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False)
    old_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    new_value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    __table_args__ = (Index("ix_audit_logs_entity", "entity_type", "entity_id"),)