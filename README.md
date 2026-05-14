# University Dean Office - Red Diploma Service

Production-grade microservice for determining student qualification for honors diploma ("red diploma") based on imported Excel academic documents.

## Features

- **Excel Parsing**: Robust parsing of legacy .xls files with merged cells, irregular layouts, and dynamic structures
- **Discipline Matching**: Fuzzy matching using RapidFuzz for matching grades to curriculum disciplines
- **GPA Calculation**: Calculate Grade Point Average with proper handling of elective/optional courses
- **Qualification Engine**: Business rules for honors diploma determination
- **REST API**: Full REST API for import, calculation, and export operations
- **PostgreSQL**: Normalized database schema with SQLAlchemy 2.0 async ORM
- **Docker**: Complete containerization with Docker Compose

## Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.12 |
| Framework | FastAPI |
| Database | PostgreSQL 15 |
| ORM | SQLAlchemy 2.0 (async) |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Excel Processing | OpenPyXL, xlrd, pandas |
| Fuzzy Matching | RapidFuzz |
| Containerization | Docker |

## Architecture

```
app/
├── api/                  # REST API routes
│   └── routes/
├── core/                 # Core configuration
├── models/               # SQLAlchemy entities & enums
├── repositories/         # Database repositories
├── services/             # Business logic
│   ├── excel_parser/     # Excel parsing engine
│   ├── discipline_matcher/
│   ├── diploma_calculation/
│   ├── validation/
│   └── export/
├── schemas/              # Pydantic schemas
└── main.py               # Application entry point
```

## Prerequisites

- Python 3.12
- PostgreSQL 15
- Docker & Docker Compose

## Quick Start

### Using Docker (Recommended)

1. Clone the repository
2. Start services:
```bash
docker-compose up -d
```

3. Access the API at http://localhost:8000
4. Visit Swagger docs at http://localhost:8000/docs

### Local Development

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up PostgreSQL and update `.env` file

4. Run database migrations:
```bash
alembic upgrade head
```

5. Start the application:
```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Imports
- `POST /imports/upload` - Upload Excel file
- `GET /imports` - List imports
- `GET /imports/{id}` - Get import details
- `GET /imports/{id}/errors` - Get import errors

### Calculations
- `POST /calculations/run/{group_id}` - Run calculation
- `GET /calculations/results/{group_id}` - Get results

### Exports
- `GET /exports/red-diploma/{group_id}` - Export Excel report

### Students
- `GET /students` - List students
- `GET /students/{id}` - Get student details

### System
- `GET /health` - Health check
- `GET /` - Root endpoint

## Business Rules

Student qualifies for honors diploma when:

1. **GPA >= 4.75** (only non-elective, non-optional, non-pass grades)
2. **No SATISFACTORY grades** in the calculation
3. **State exam grade = EXCELLENT** (keywords: ГИА, Государственный экзамен)
4. **VKR grade = EXCELLENT** (keywords: Защита ВКР, Подготовка к защите ВКР)

### Grade Mapping

| Russian | English | Numeric |
|---------|---------|---------|
| отл | EXCELLENT | 5 |
| хор | GOOD | 4 |
| уд | SATISFACTORY | 3 |
| зчт | PASS | excluded from GPA |
| н/д | NOT_DEFINED | null |

## Excel File Types

### Student Grades (Группа 1.xls, Группа 2.xls)
- Contains student grades table
- Dynamic discipline columns
- Discipline metadata table below

### Curriculum (План АСУ-22-1б.xls)
- Educational plan with disciplines
- Contains semester, workload, elective flags

### Student List (БИС-19-1б.xls)
- Official student lists
- Diploma distinction marks

## Testing

Run tests:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest --cov=app tests/
```

## Configuration

Environment variables (see `.env.example`):

- `DATABASE_URL` - PostgreSQL connection string
- `POSTGRES_*` - PostgreSQL configuration
- `APP_HOST`, `APP_PORT` - Server configuration
- `LOG_LEVEL` - Logging level
- `GPA_THRESHOLD` - Minimum GPA for diploma (default: 4.75)

## License

MIT