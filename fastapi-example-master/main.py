import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.controllers.products import router as products_router

app = FastAPI(
    title="Shoe Store API",
    version="1.0.0",
    description="API для онлайн-магазина обуви",
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router)


@app.get("/")
def root():
    return {"message": "Это API для онлайн-магазина"}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8002"))
    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)