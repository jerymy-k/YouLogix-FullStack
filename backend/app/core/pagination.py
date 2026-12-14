from enum import Enum
from math import ceil
from typing import Generic, TypeVar

from fastapi import Query
from pydantic import BaseModel
from sqlalchemy import Select, asc, desc, func, select
from sqlalchemy.orm import Session

T = TypeVar("T")


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


class PaginationParams:
    def __init__(
        self,
        page: int = Query(1, ge=1, description="Numéro de page"),
        size: int = Query(10, ge=1, le=100, description="Éléments par page"),
        sort_by: str = Query("id", description="Champ de tri"),
        order: SortOrder = Query(SortOrder.ASC, description="Ordre de tri"),
    ) -> None:
        self.page = page
        self.size = size
        self.sort_by = sort_by
        self.order = order


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int


def paginate(
    db: Session,
    stmt: Select,
    model: type,
    params: PaginationParams,
    allowed_sort: set[str],
) -> tuple[list, int]:
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    sort_field = params.sort_by if params.sort_by in allowed_sort else "id"
    column = getattr(model, sort_field)
    stmt = stmt.order_by(desc(column) if params.order == SortOrder.DESC else asc(column))

    offset = (params.page - 1) * params.size
    items = list(db.scalars(stmt.offset(offset).limit(params.size)).all())
    return items, total


def build_page(items: list[T], total: int, params: PaginationParams) -> Page[T]:
    return Page[T](
        items=items,
        total=total,
        page=params.page,
        size=params.size,
        pages=ceil(total / params.size) if total else 0,
    )
