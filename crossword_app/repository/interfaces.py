from __future__ import annotations

from abc import ABC, abstractmethod

from crossword_app.models.entities import DataDocument
from crossword_app.services.validation import ValidationReport


class PuzzleSetRepository(ABC):
    """Abstract repository for loading/saving puzzle sets."""

    @abstractmethod
    def load(self) -> tuple[DataDocument, ValidationReport]:
        """Load the data document and return (document, validation_report)."""

    @abstractmethod
    def save(self, doc: DataDocument) -> None:
        """Persist the given data document."""
