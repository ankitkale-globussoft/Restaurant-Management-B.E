import asyncio
import logging

from app.core.logging import logger
from app.db.session import async_session_maker
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.services.auth import get_password_hash
from app.core.settings import settings

async def init_db() -> None:
    async with async_session_maker() as session:
        # Define default permissions
        perms = [
            "create_orders",
            "cancel_orders",
            "view_reports",
            "manage_inventory",
            "manage_staff",
        ]
        
        permission_objects = {}
        for p_name in perms:
            # Check if exists
            logger.info(f"Creating permission {p_name}")
            perm = Permission(name=p_name, description=f"Allows {p_name}")
            session.add(perm)
            permission_objects[p_name] = perm
            
        await session.commit()
        
        # Define roles
        # Admin gets everything
        admin_role = Role(name="Admin", description="System Administrator")
        admin_role.permissions = list(permission_objects.values())
        session.add(admin_role)
        
        manager_role = Role(name="Manager")
        manager_role.permissions = [
            permission_objects["create_orders"],
            permission_objects["cancel_orders"],
            permission_objects["view_reports"],
            permission_objects["manage_inventory"]
        ]
        session.add(manager_role)
        
        cashier_role = Role(name="Cashier")
        cashier_role.permissions = [
            permission_objects["create_orders"],
            permission_objects["cancel_orders"]
        ]
        session.add(cashier_role)
        
        await session.commit()

        # Create first Admin User
        admin_user = User(
            username="admin",
            email="admin@restaurant.local",
            password_hash=get_password_hash("admin123"),
            is_active=True,
            roles=[admin_role]
        )
        session.add(admin_user)
        await session.commit()
        
        logger.info("Database initialization completed with default 'admin' user created.")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(init_db())
