from sqlalchemy import inspect
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    def as_dict(self) -> dict:
        return {column.key: getattr(self, column.key) for column in inspect(self).mapper.column_attrs}

