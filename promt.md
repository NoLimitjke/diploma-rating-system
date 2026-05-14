Act as a principal backend architect and senior Python engineer.

You are developing a production-grade university dean office microservice.

The system determines whether students qualify for an honors diploma ("red diploma") based on imported Excel academic documents.

IMPORTANT:
This is NOT a simple CRUD project.
This is a complex Excel parsing and academic calculation system.

Use:
- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic
- Pydantic v2
- OpenPyXL
- xlrd
- Pandas
- RapidFuzz
- Docker
- Async SQLAlchemy
- REST API

========================================
REAL EXCEL FILE CHARACTERISTICS
========================================

The uploaded university Excel files:
- are legacy .xls files
- contain merged cells
- contain irregular layouts
- contain empty rows
- contain service blocks
- tables do NOT start at fixed row positions
- headers may shift
- discipline mappings use numeric identifiers
- multiple logical tables may exist inside one sheet
- data must be extracted using positional and semantic parsing

DO NOT assume stable Excel coordinates.

Implement resilient parsing strategies.

========================================
SYSTEM MODULE PURPOSE
========================================

This module is part of a larger university dean office ecosystem.

The module must:
- expose REST API
- support future integration
- be isolated as a reusable service
- support auditability
- support recalculation
- support import history

========================================
INPUT FILE TYPES
========================================

----------------------------------------
FILE TYPE #1 — CURRENT STUDENT GRADES
----------------------------------------

Contains:
- Faculty
- Education form
- Semester
- Course
- Group name

Contains students grades table.

Table structure:
- student number
- student full name
- dynamic discipline number columns

Example grades:
- "отл"
- "хор"
- "уд"
- "зчт"
- "н/д"

Below the student table exists another table with discipline metadata:
- discipline numeric identifier
- discipline name
- teacher
- grade sheet
- date

The discipline identifier links grades to disciplines.

Parser must automatically detect:
- student table region
- discipline metadata region

----------------------------------------
FILE TYPE #2 — CURRICULUM / EDUCATION PLAN
----------------------------------------

Contains:
- faculty
- specialization
- degree type
- education form
- program direction

Contains curriculum disciplines:
- discipline name
- semester
- elective flag
- optional flag
- discipline duration
- workload metadata

The curriculum file contains:
- merged cells
- nested headers
- multiple header rows
- complex table layout

Parser must use semantic table detection.

----------------------------------------
FILE TYPE #3 — STUDENT LISTS
----------------------------------------

Contains:
- official student lists
- diploma distinction marks
- specialization metadata

Must support future integration.

========================================
ARCHITECTURE REQUIREMENTS
========================================

Use clean architecture with strict separation of concerns.

Required structure:

app/
├── api/
├── core/
├── models/
├── repositories/
├── services/
│   ├── excel_parser/
│   ├── discipline_matching/
│   ├── diploma_calculation/
│   ├── validation/
│   └── export/
├── tasks/
├── templates/
├── tests/
└── utils/

========================================
PARSER REQUIREMENTS
========================================

Implement parser engine architecture.

Required parser modules:
- base_parser.py
- grades_parser.py
- curriculum_parser.py
- student_registry_parser.py
- normalization.py
- validators.py
- table_detector.py
- discipline_matcher.py

Implement:
- merged cell handling
- semantic header detection
- regex-based section detection
- dynamic row scanning
- normalized string matching
- fuzzy matching via RapidFuzz

========================================
DATA NORMALIZATION
========================================

Implement normalization layer.

Normalize:
- discipline names
- teacher names
- group names
- whitespace
- line breaks
- grade values

Map grades:
- "отл" -> EXCELLENT -> 5
- "хор" -> GOOD -> 4
- "уд" -> SATISFACTORY -> 3
- "зчт" -> PASS -> excluded from GPA
- "н/д" -> NOT_DEFINED

========================================
DISCIPLINE MATCHING
========================================

Implement DisciplineMatcherService.

Must support:
- matching by numeric identifier
- matching by normalized name
- fuzzy matching
- aliases
- multi-semester disciplines

Implement confidence scoring.

========================================
BUSINESS RULES
========================================

Calculate student qualification for honors diploma.

Rules:
1. Ignore PASS disciplines
2. Ignore elective disciplines
3. Ignore optional disciplines
4. GPA >= 4.75
5. No SATISFACTORY grades
6. State exam grade must be EXCELLENT
7. Thesis/VKR grade must be EXCELLENT

IMPORTANT:
Do NOT rely on exact string matching for:
- VKR
- State exam

Use keyword matching.

Examples:
- "ГИА"
- "Государственный экзамен"
- "Защита ВКР"
- "Подготовка к защите ВКР"

========================================
EXPLANATION ENGINE
========================================

For every calculation generate explanation payload.

Example:

{
  "student": "Иванов И.И.",
  "qualified": false,
  "average": 4.71,
  "reasons": [
    "Average score below 4.75",
    "Found satisfactory grade in Physics"
  ]
}

========================================
DATABASE REQUIREMENTS
========================================

Use PostgreSQL.

Implement normalized schema.

Required entities:
- Faculty
- Program
- Group
- Student
- Discipline
- CurriculumDiscipline
- StudentGrade
- ImportSession
- ImportError
- ParsedSnapshot
- CalculationResult
- AuditLog

Use:
- UUID PKs
- enums
- timestamps
- indexes
- foreign keys

========================================
IMPORT PIPELINE
========================================

Implement import state machine.

States:
- UPLOADED
- VALIDATING
- PARSING
- MATCHING
- CALCULATING
- COMPLETED
- FAILED

========================================
API REQUIREMENTS
========================================

Implement REST API.

IMPORT:
- POST /imports/upload
- GET /imports
- GET /imports/{id}
- GET /imports/{id}/errors

CALCULATIONS:
- POST /calculations/run/{group_id}
- GET /calculations/results/{group_id}

EXPORT:
- GET /exports/red-diploma/{group_id}

STUDENTS:
- GET /students
- GET /students/{id}

SYSTEM:
- GET /health

========================================
EXPORT REQUIREMENTS
========================================

Generate Excel export using XLSX template.

Export columns:
- Student name
- GPA
- Qualification status
- Rejection reasons
- State exam grade
- VKR grade

========================================
BACKGROUND PROCESSING
========================================

Use background task processing.

Requirements:
- async imports
- progress tracking
- retry support
- import logs

========================================
TESTING
========================================

Implement:
- parser tests
- business logic tests
- repository tests
- API integration tests

========================================
OUTPUT REQUIREMENTS
========================================

Generate:
1. Full project structure
2. Docker setup
3. Database schema
4. SQLAlchemy models
5. Alembic migrations
6. FastAPI routes
7. Pydantic schemas
8. Parser engine
9. Discipline matcher
10. GPA calculation service
11. Excel export service
12. Error handling
13. Logging
14. Example requests
15. Example responses
16. README
17. Architecture explanation

Code must be scalable, production-ready, modular, and enterprise-level.