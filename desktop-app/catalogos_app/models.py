from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path


@dataclass(slots=True)
class Product:
    row_number: int
    name: str
    category: str
    brand: str = "Marca desconocida"
    sku: str = ""
    sale_price: Decimal | None = None
    wholesale_price: Decimal | None = None
    cost_price: Decimal | None = None
    margin: Decimal | None = None
    size: str = ""
    presentation: str = ""
    description: str = ""
    image_ref: str = ""
    organic: bool | None = None
    vegan: bool | None = None
    gluten_free: bool | None = None
    image_path: Path | None = None
    source_values: dict[str, object] = field(default_factory=dict)


@dataclass(slots=True)
class Issue:
    row_number: int
    field: str
    message: str
    severity: str = "error"


@dataclass(slots=True)
class ImportResult:
    products: list[Product] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    source_path: Path | None = None
    source_headers: list[str] = field(default_factory=list)

    @property
    def errors(self) -> list[Issue]:
        return [issue for issue in self.issues if issue.severity == "error"]

    @property
    def warnings(self) -> list[Issue]:
        return [issue for issue in self.issues if issue.severity == "warning"]

    @property
    def excluded(self) -> list[Issue]:
        """Observaciones de filas descartadas del catálogo y pendientes de confirmación."""
        return [issue for issue in self.issues if issue.severity == "excluded"]

    @property
    def can_generate(self) -> bool:
        return bool(self.products) and not self.errors
