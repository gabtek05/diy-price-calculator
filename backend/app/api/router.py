from fastapi import APIRouter

from app.api.routes import admin, auth, health, material_templates, projects, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(projects.router)
api_router.include_router(material_templates.router)
api_router.include_router(admin.router)
