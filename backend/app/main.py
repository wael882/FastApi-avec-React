from fastapi import FastAPI
from app.routers import tasks
from app.database import Base, engine
from app.routers import user
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
Base.metadata.create_all(bind=engine)


# middleware pour le CORS( permet la communiquation avec le forntend)
origins = [
    "http://localhost:5173",  # Vite (React) 
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#route api
app.include_router(tasks.router)
app.include_router(user.router)

@app.get("/")
def read_root():    
    return {"Hello": "World"}


