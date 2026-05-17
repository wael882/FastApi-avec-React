from fastapi import APIRouter
from app.schemas.tasks import TaskCreate, TaskOut
from sqlalchemy.orm import Session
from fastapi import Depends
from app.database import get_db
from app.models.task import Task
from fastapi import HTTPException
from app.core.security import get_current_user

router = APIRouter(prefix="/tasks", tags=["tasks"])




@router.post("/", response_model=TaskOut)
def Task_create(task: TaskCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    db_task = Task(**task.model_dump(), user_id=current_user.id)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task
    


@router.get("/")
def tasks_list(db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    all = db.query(Task).filter(Task.user_id == current_user.id).all()
    return all


@router.put("/{task_id}", response_model=TaskOut)
def task_update(task_id: int,  task: TaskCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    find_task = db.query(Task).filter(Task.id == task_id).first()
    if not find_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    find_task.title = task.title
    find_task.description = task.description
    find_task.done = task.done

    db.commit()
    db.refresh(find_task)
    return find_task
