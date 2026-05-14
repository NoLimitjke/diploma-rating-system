"""Database enumerations."""
import enum


class ImportState(enum.Enum):
    """Import session state."""
    UPLOADED = "uploaded"
    VALIDATING = "validating"
    PARSING = "parsing"
    MATCHING = "matching"
    CALCULATING = "calculating"
    COMPLETED = "completed"
    FAILED = "failed"


class GradeType(enum.Enum):
    """Student grade types."""
    EXCELLENT = "excellent"
    GOOD = "good"
    SATISFACTORY = "satisfactory"
    PASS = "pass"
    NOT_DEFINED = "not_defined"


class FileType(enum.Enum):
    """Import file types."""
    GRADES = "grades"
    CURRICULUM = "curriculum"
    STUDENT_LIST = "student_list"


class DegreeType(enum.Enum):
    """Degree types."""
    BACHELOR = "bachelor"
    SPECIALIST = "specialist"
    MASTER = "master"

    @property
    def display_name(self) -> str:
        return {
            DegreeType.BACHELOR: "Бакалавр",
            DegreeType.SPECIALIST: "Специалист",
            DegreeType.MASTER: "Магистр",
        }[self]


class EducationForm(enum.Enum):
    """Education forms."""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    EVENING = "evening"
    DISTANCE = "distance"

    @property
    def display_name(self) -> str:
        return {
            EducationForm.FULL_TIME: "Очная",
            EducationForm.PART_TIME: "Заочная",
            EducationForm.EVENING: "Очно-заочная",
            EducationForm.DISTANCE: "Дистанционная",
        }[self]