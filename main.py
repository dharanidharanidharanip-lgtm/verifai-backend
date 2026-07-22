from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.image import router as image_router
from routes.text import router as text_router
from routes.url import router as url_router


app = FastAPI(
    title="VerifAI API",
    description="AI-powered fake content detection platform",
    version="1.0.0",
)


# CORS Configuration
# Allows the Next.js frontend to communicate with FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register Detection Routes
app.include_router(
    image_router,
    prefix="/api/verify",
    tags=["Image Detection"],
)

app.include_router(
    text_router,
    prefix="/api/verify",
    tags=["Text Detection"],
)

app.include_router(
    url_router,
    prefix="/api/verify",
    tags=["URL Detection"],
)


# Root Endpoint
@app.get("/")
def root():
    return {
        "name": "VerifAI",
        "message": "One Score. Every Fake. Explained.",
        "status": "online",
    }


# Health Check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "VerifAI Backend",
    }