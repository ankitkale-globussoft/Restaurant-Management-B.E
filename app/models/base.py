import re
from typing import Any
from sqlalchemy.orm import DeclarativeBase, declared_attr

# Pre-compile the regex since it's used heavily
camel_case_pattern = re.compile(r"(?<!^)(?=[A-Z])")

class Base(DeclarativeBase):
    id: Any
    __name__: str

    # Generate __tablename__ automatically from class name
    @declared_attr.directive
    def __tablename__(cls) -> str:
        return camel_case_pattern.sub("_", cls.__name__).lower()
