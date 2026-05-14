"""Discipline matching service with fuzzy matching."""
from typing import Optional
import logging
from rapidfuzz import fuzz, process
from app.services.excel_parser.normalization import normalize_discipline_name

logger = logging.getLogger(__name__)


class MatchResult:
    """Match result with confidence score."""

    def __init__(
        self,
        matched_id: str,
        matched_name: str,
        confidence: float,
        match_type: str,
    ):
        self.matched_id = matched_id
        self.matched_name = matched_name
        self.confidence = confidence
        self.match_type = match_type

    def __repr__(self):
        return f"MatchResult(id={self.matched_id}, name={self.matched_name}, confidence={self.confidence:.2f}, type={self.match_type})"


class DisciplineMatcherService:
    """Service for matching disciplines between grades and curriculum."""

    EXACT_THRESHOLD = 100
    HIGH_THRESHOLD = 90
    MEDIUM_THRESHOLD = 75
    LOW_THRESHOLD = 60

    def __init__(self):
        """Initialize discipline matcher."""
        self.discipline_cache = {}
        self.aliases = self._load_aliases()

    def _load_aliases(self) -> dict:
        """Load common discipline aliases."""
        return {
            "математика": ["математический анализ", "высшая математика", "матем"],
            "физика": ["физика и техника", "прикладная физика"],
            "информатика": ["информационные технологии", "ит", "инф"],
            "программирование": ["программирование и алгоритмизация", "языки программирования"],
            "базы данных": ["бд", "системы баз данных", " субд"],
            "сети": ["компьютерные сети", "сетевые технологии"],
            "экономика": ["экономическая теория", "микроэкономика", "макроэкономика"],
            "менеджмент": ["менеджмент и маркетинг", "основы менеджмента"],
            "право": ["правоведение", "основы права", "юридические дисциплины"],
            "история": ["история россии", "отечественная история"],
            "философия": ["философия и культурология", "социальная философия"],
            "английский": ["английский язык", "иностранный язык", "english"],
            "физкультура": ["физическая культура", "физвоспитание", "фк"],
        }

    def add_discipline(self, discipline_id: str, name: str, code: Optional[str] = None) -> None:
        """Add discipline to matching cache."""
        normalized = normalize_discipline_name(name)
        self.discipline_cache[discipline_id] = {
            "id": discipline_id,
            "name": name,
            "normalized": normalized,
            "code": code,
        }

    def match_by_id(self, grade_discipline_id: int) -> Optional[MatchResult]:
        """Match discipline by numeric identifier."""
        for disc_id, disc_data in self.discipline_cache.items():
            if str(disc_id) == str(grade_discipline_id):
                return MatchResult(
                    matched_id=disc_id,
                    matched_name=disc_data["name"],
                    confidence=100.0,
                    match_type="exact_id",
                )
        return None

    def match_by_name(
        self,
        grade_name: str,
        threshold: float = MEDIUM_THRESHOLD,
    ) -> Optional[MatchResult]:
        """Match discipline by normalized name."""
        if not grade_name:
            return None

        grade_normalized = normalize_discipline_name(grade_name)
        if not grade_normalized:
            return None

        best_match = None
        best_score = 0

        for disc_id, disc_data in self.discipline_cache.items():
            disc_normalized = disc_data.get("normalized", "")
            if not disc_normalized:
                continue

            score = fuzz.ratio(grade_normalized, disc_normalized)
            if score > best_score:
                best_score = score
                best_match = disc_data

        if best_match and best_score >= threshold:
            return MatchResult(
                matched_id=best_match["id"],
                matched_name=best_match["name"],
                confidence=best_score,
                match_type="fuzzy_name" if best_score < self.HIGH_THRESHOLD else "name",
            )

        return self._match_with_aliases(grade_normalized, threshold)

    def _match_with_aliases(
        self,
        normalized_name: str,
        threshold: float,
    ) -> Optional[MatchResult]:
        """Match using aliases."""
        for alias_key, alias_variants in self.aliases.items():
            for variant in alias_variants:
                if variant in normalized_name or normalized_name in variant:
                    for disc_id, disc_data in self.discipline_cache.items():
                        disc_normalized = disc_data.get("normalized", "")
                        if alias_key in disc_normalized or normalize_discipline_name(alias_key) in disc_normalized:
                            score = 85.0
                            return MatchResult(
                                matched_id=disc_id,
                                matched_name=disc_data["name"],
                                confidence=score,
                                match_type="alias",
                            )
        return None

    def match_best(
        self,
        grade_discipline_id: Optional[int] = None,
        grade_name: Optional[str] = None,
    ) -> Optional[MatchResult]:
        """Find best match using all strategies."""
        if grade_discipline_id is not None:
            result = self.match_by_id(grade_discipline_id)
            if result:
                logger.debug(f"Matched by ID: {grade_discipline_id} -> {result}")
                return result

        if grade_name:
            result = self.match_by_name(grade_name)
            if result:
                logger.debug(f"Matched by name: {grade_name} -> {result}")
                return result

        logger.debug(f"No match found for id={grade_discipline_id}, name={grade_name}")
        return None

    def get_match_confidence(self, match_result: Optional[MatchResult]) -> str:
        """Get human-readable confidence level."""
        if not match_result:
            return "no_match"
        if match_result.confidence >= self.HIGH_THRESHOLD:
            return "high"
        if match_result.confidence >= self.MEDIUM_THRESHOLD:
            return "medium"
        return "low"

    def clear_cache(self) -> None:
        """Clear discipline cache."""
        self.discipline_cache.clear()