from sqlalchemy.orm import Session
from datetime import date
from core.models import TaskDB, TaskCreateSchema, TaskResponseSchema

class TaskManager:
    def __init__(self, session: Session, user_id: int):
        self.session = session
        self.user_id = user_id

    def add_task(self, task_data: TaskCreateSchema) -> TaskResponseSchema:
        """Crea una nueva tarea validada en la base de datos."""
        new_task = TaskDB(
            user_id=self.user_id,
            title=task_data.title,
            description=task_data.description,
            due_date=task_data.due_date
        )
        self.session.add(new_task)
        self.session.commit()
        self.session.refresh(new_task)
        
        # Retornamos el objeto validado por Pydantic
        return TaskResponseSchema.model_validate(new_task)

    def get_pending_tasks(self) -> list[TaskResponseSchema]:
        """Obtiene todas las tareas no completadas del usuario."""
        tasks = self.session.query(TaskDB).filter(
            TaskDB.user_id == self.user_id,
            TaskDB.is_completed == False
        ).order_by(TaskDB.due_date).all()
        
        return [TaskResponseSchema.model_validate(t) for t in tasks]

    def get_todays_tasks(self) -> list[TaskResponseSchema]:
        """Filtra las tareas pendientes que vencen hoy."""
        today = date.today()
        tasks = self.session.query(TaskDB).filter(
            TaskDB.user_id == self.user_id,
            TaskDB.is_completed == False,
            TaskDB.due_date == today
        ).all()
        
        return [TaskResponseSchema.model_validate(t) for t in tasks]

    def mark_completed(self, task_id: int) -> bool:
        """Marca una tarea como completada."""
        task = self.session.query(TaskDB).filter(
            TaskDB.id == task_id, 
            TaskDB.user_id == self.user_id
        ).first()
        
        if task:
            task.is_completed = True
            self.session.commit()
            return True
        return False