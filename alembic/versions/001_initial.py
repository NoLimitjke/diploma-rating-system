"""Initial database schema

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'faculties',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('code', sa.String(50), nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'programs',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('code', sa.String(50), nullable=False, unique=True),
        sa.Column('degree_type', sa.Enum('BACHELOR', 'SPECIALIST', 'MASTER', name='degreetype'), nullable=False),
        sa.Column('faculty_id', sa.String(36), sa.ForeignKey('faculties.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'curricula',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('code', sa.String(50), nullable=False),
        sa.Column('program_id', sa.String(36), sa.ForeignKey('programs.id'), nullable=False),
        sa.Column('education_form', sa.Enum('FULL_TIME', 'PART_TIME', 'EVENING', 'DISTANCE', name='educationform'), nullable=False),
        sa.Column('enrollment_year', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'groups',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('program_id', sa.String(36), sa.ForeignKey('programs.id'), nullable=False),
        sa.Column('enrollment_year', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_groups_name_program', 'groups', ['name', 'program_id'])

    op.create_table(
        'disciplines',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('code', sa.String(50), nullable=True),
        sa.Column('semester', sa.Integer(), nullable=True),
        sa.Column('is_elective', sa.Boolean(), default=False),
        sa.Column('is_optional', sa.Boolean(), default=False),
        sa.Column('is_state_exam', sa.Boolean(), default=False),
        sa.Column('is_vkr', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_disciplines_name', 'disciplines', ['name'])

    op.create_table(
        'students',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('full_name', sa.String(255), nullable=False),
        sa.Column('student_number', sa.String(50), nullable=False),
        sa.Column('group_id', sa.String(36), sa.ForeignKey('groups.id'), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_students_number_group', 'students', ['student_number', 'group_id'])

    op.create_table(
        'curriculum_disciplines',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('curriculum_id', sa.String(36), sa.ForeignKey('curricula.id'), nullable=False),
        sa.Column('discipline_id', sa.String(36), sa.ForeignKey('disciplines.id'), nullable=False),
        sa.Column('workload_lecture', sa.Integer(), nullable=True),
        sa.Column('workload_practice', sa.Integer(), nullable=True),
        sa.Column('workload_lab', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'student_grades',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('student_id', sa.String(36), sa.ForeignKey('students.id'), nullable=False),
        sa.Column('discipline_id', sa.String(36), sa.ForeignKey('disciplines.id'), nullable=False),
        sa.Column('import_session_id', sa.String(36), sa.ForeignKey('import_sessions.id'), nullable=True),
        sa.Column('grade', sa.Enum('EXCELLENT', 'GOOD', 'SATISFACTORY', 'PASS', 'NOT_DEFINED', name='gradetype'), nullable=False),
        sa.Column('grade_value', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_student_grades_student_discipline', 'student_grades', ['student_id', 'discipline_id'])

    op.create_table(
        'import_sessions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('file_name', sa.String(255), nullable=False),
        sa.Column('file_type', sa.Enum('GRADES', 'CURRICULUM', 'STUDENT_LIST', name='filetype'), nullable=False),
        sa.Column('state', sa.Enum('UPLOADED', 'VALIDATING', 'PARSING', 'MATCHING', 'CALCULATING', 'COMPLETED', 'FAILED', name='importstate'), default='uploaded'),
        sa.Column('error_count', sa.Integer(), default=0),
        sa.Column('processed_count', sa.Integer(), default=0),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'import_errors',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('import_session_id', sa.String(36), sa.ForeignKey('import_sessions.id'), nullable=False),
        sa.Column('row', sa.Integer(), nullable=True),
        sa.Column('column', sa.Integer(), nullable=True),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'parsed_snapshots',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('import_session_id', sa.String(36), sa.ForeignKey('import_sessions.id'), nullable=False),
        sa.Column('raw_data', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
    )

    op.create_table(
        'calculation_results',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('student_id', sa.String(36), sa.ForeignKey('students.id'), nullable=False),
        sa.Column('gpa', sa.Float(), nullable=False),
        sa.Column('qualified', sa.Boolean(), nullable=False),
        sa.Column('reasons', sa.Text(), nullable=False),
        sa.Column('state_exam_grade', sa.Enum('EXCELLENT', 'GOOD', 'SATISFACTORY', 'PASS', 'NOT_DEFINED', name='gradetype'), nullable=True),
        sa.Column('vkr_grade', sa.Enum('EXCELLENT', 'GOOD', 'SATISFACTORY', 'PASS', 'NOT_DEFINED', name='gradetype'), nullable=True),
        sa.Column('calculated_at', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_calculation_results_student', 'calculation_results', ['student_id'])

    op.create_table(
        'audit_logs',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(100), nullable=False),
        sa.Column('entity_id', sa.String(36), nullable=False),
        sa.Column('old_value', sa.Text(), nullable=True),
        sa.Column('new_value', sa.Text(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=True),
    )
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_type', 'entity_id'])


def downgrade() -> None:
    op.drop_table('audit_logs')
    op.drop_table('calculation_results')
    op.drop_table('parsed_snapshots')
    op.drop_table('import_errors')
    op.drop_table('import_sessions')
    op.drop_table('student_grades')
    op.drop_table('curriculum_disciplines')
    op.drop_table('students')
    op.drop_table('disciplines')
    op.drop_table('groups')
    op.drop_table('curricula')
    op.drop_table('programs')
    op.drop_table('faculties')