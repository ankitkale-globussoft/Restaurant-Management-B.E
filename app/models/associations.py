from sqlalchemy import Column, ForeignKey, Table, Float
from app.models.base import Base

user_role = Table(
    "user_role",
    Base.metadata,
    Column("user_id", ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", ForeignKey("role.id", ondelete="CASCADE"), primary_key=True),
)

role_permission = Table(
    "role_permission",
    Base.metadata,
    Column("role_id", ForeignKey("role.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", ForeignKey("permission.id", ondelete="CASCADE"), primary_key=True),
)

menu_item_addon = Table(
    "menu_item_addon",
    Base.metadata,
    Column("menu_item_id", ForeignKey("menu_item.id", ondelete="CASCADE"), primary_key=True),
    Column("addon_id", ForeignKey("addon.id", ondelete="CASCADE"), primary_key=True),
)

menu_item_ingredient = Table(
    "menu_item_ingredient",
    Base.metadata,
    Column("menu_item_id", ForeignKey("menu_item.id", ondelete="CASCADE"), primary_key=True),
    Column("ingredient_id", ForeignKey("ingredient.id", ondelete="CASCADE"), primary_key=True),
    Column("quantity", Float, default=1.0), # Quantity of ingredient per menu item
)
