import logging
from uuid import UUID

import httpx
from fastapi import HTTPException
from sqlalchemy import select

from app.core.config import settings
from app.models import Profile

logger = logging.getLogger(__name__)


class AuthAdmin:
    def __init__(self):
        key = settings.SUPABASE_SERVICE_ROLE_KEY.get_secret_value()
        if not settings.SUPABASE_URL or not key:
            raise HTTPException(
                503,
                "Falta configurar SUPABASE_SERVICE_ROLE_KEY en el backend para crear cuentas de conductores",
            )
        self.url = settings.SUPABASE_URL.rstrip("/") + "/auth/v1/admin/users"
        self.headers = {"apikey": key, "Authorization": f"Bearer {key}"}

    async def create(self, account, driver):
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                response = await client.post(
                    self.url,
                    headers=self.headers,
                    json={
                        "email": account.email,
                        "password": account.password.get_secret_value(),
                        "email_confirm": True,
                        "user_metadata": {"name": driver.name},
                    },
                )
            if not response.is_success:
                code = response.json().get("code", "")
                if code in ("email_exists", "user_already_exists"):
                    raise HTTPException(
                        409, "Ese correo ya tiene una cuenta; utilice otro correo"
                    )
                if response.status_code in (400, 422):
                    raise HTTPException(
                        422,
                        "Supabase rechazó el correo o la contraseña; revise sus requisitos de contraseña",
                    )
                raise HTTPException(
                    503,
                    "No se pudo crear la cuenta en Supabase; revise la configuración del backend",
                )
            return UUID(response.json()["id"])
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise HTTPException(
                503,
                "No se pudo confirmar la creación de la cuenta en Supabase; revise el servicio antes de reintentar",
            ) from None

    async def delete_created(self, user_id):
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.delete(
                f"{self.url}/{user_id}", headers=self.headers
            )
            if response.status_code != 404:
                response.raise_for_status()


async def provision_account(db, driver, account):
    provider = AuthAdmin()
    # Validate driver constraints before creating any external identity.
    await db.flush()
    if (
        await db.execute(select(Profile.id).where(Profile.driver_id == driver.id))
    ).first():
        raise HTTPException(409, "Este conductor ya tiene una cuenta vinculada")
    uid = await provider.create(account, driver)
    try:
        profile = await db.get(Profile, uid)
        if profile is not None and (
            profile.role != "driver" or profile.driver_id is not None
        ):
            raise HTTPException(409, "El perfil de la nueva cuenta ya está vinculado")
        if profile is None:
            profile = Profile(id=uid)
            db.add(profile)
        profile.name = driver.name
        profile.role = "driver"
        profile.driver_id = driver.id
        profile.avatar_initials = driver.avatar_initials
        await db.commit()
    except Exception:
        await db.rollback()
        try:
            # Compensate only the identity created by this request, never an existing user.
            await provider.delete_created(uid)
        except Exception:
            logger.error(
                "Account provisioning cleanup required for new Auth user %s", uid
            )
            raise HTTPException(
                503,
                "No se pudo vincular la cuenta. El administrador debe revisar el usuario recién creado en Supabase antes de reintentar",
            ) from None
        raise
    return uid
