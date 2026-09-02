import re
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.models.organization import Organization
from app.models.user import User, UserRole
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.demo_seed_service import seed_factory_demo
from app.services.exceptions import EmailAlreadyRegistered, InvalidCredentials


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "org"


async def register(db: AsyncSession, data: RegisterRequest) -> tuple[User, str]:
    users = UserRepository(db)
    orgs = OrganizationRepository(db)

    if await users.get_by_email(data.email) is not None:
        raise EmailAlreadyRegistered

    base_slug = _slugify(data.organization_name)
    slug = base_slug
    suffix = 1
    while await orgs.get_by_slug(slug) is not None:
        suffix += 1
        slug = f"{base_slug}-{suffix}"

    organization = await orgs.create(Organization(name=data.organization_name, slug=slug))

    # The first user of a new organization is its admin.
    user = await users.create(
        User(
            organization_id=organization.id,
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=UserRole.admin,
        )
    )

    # New organizations start with a demo environment so Command Center,
    # Digital Twin, and Analytics have real (if synthetic) data to show
    # instead of an empty state on day one — see demo_seed_service.
    await seed_factory_demo(db, organization.id)
    await db.commit()

    token = create_access_token(user_id=user.id, organization_id=organization.id, role=user.role)
    return user, token


async def login(db: AsyncSession, data: LoginRequest) -> tuple[User, str]:
    users = UserRepository(db)
    user = await users.get_by_email(data.email)

    if user is None or not user.is_active or not verify_password(data.password, user.hashed_password):
        raise InvalidCredentials

    token = create_access_token(
        user_id=user.id, organization_id=user.organization_id, role=user.role
    )
    return user, token


async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await UserRepository(db).get_by_id(user_id)
