from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# ==========================================
# MODELOS DE BASE DE DATOS (SQLAlchemy)
# ==========================================

class UserDB(Base):
    __tablename__ = "user_profile"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    # Relación 1 a muchos: Un usuario tiene muchas tareas
    tasks = relationship("TaskDB", back_populates="owner", cascade="all, delete-orphan")

class TaskDB(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user_profile.id"), nullable=False)
    title = Column(String(100), nullable=False)
    description = Column(String(255), nullable=True)
    due_date = Column(Date, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    
    owner = relationship("UserDB", back_populates="tasks")


# ==========================================
# ESQUEMAS DE VALIDACIÓN (Pydantic)
# ==========================================

class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str = Field(..., min_length=2, max_length=50)

# Esquema para CREAR una tarea (lo que ingresa el usuario)
class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=255)
    due_date: Optional[date] = None

# Esquema para LEER una tarea (lo que sale de la DB hacia la interfaz)
class TaskResponseSchema(TaskCreateSchema):
    model_config = ConfigDict(from_attributes=True)
    id: int
    is_completed: bool
    created_at: datetime