from decimal import Decimal
from typing import Literal
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field
from .database import get_db_connection


router = APIRouter(prefix="/products", tags=["products"])


class ShoeCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, description="Название обуви")
    size: Decimal = Field(..., gt=0, le=60, description="Размер")
    price: Decimal = Field(..., gt=0, description="Цена")


class ShoeUpdate(ShoeCreate):
    pass


@router.get("/")
def get_shoes(
    sorting: Literal["asc", "desc"] | None = Query(
        default=None,
        description="Сортировка по названию: asc (А-Я) или desc (Я-А)",
    )
):
    sql = "SELECT id, title, size, price FROM products"
    if sorting == "asc":
        sql += " ORDER BY title COLLATE utf8mb4_unicode_ci ASC"
    elif sorting == "desc":
        sql += " ORDER BY title COLLATE utf8mb4_unicode_ci DESC"

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка чтения товаров из БД",
        ) from exc


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_shoe(item: ShoeCreate):
    sql = "INSERT INTO products (title, size, price) VALUES (%s, %s, %s)"
    params = (item.title.strip(), item.size, item.price)
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                new_id = cur.lastrowid
        return {"id": new_id, **item.model_dump()}
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка добавления товара в БД",
        ) from exc


@router.put("/{shoe_id}")
def update_shoe(shoe_id: int, item: ShoeUpdate):
    if shoe_id <= 0:
        raise HTTPException(status_code=400, detail="ID должен быть положительным")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE products SET title = %s, size = %s, price = %s WHERE id = %s",
                    (item.title.strip(), item.size, item.price, shoe_id),
                )
                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Товар не найден")
        return {"id": shoe_id, **item.model_dump()}
    except HTTPException:
        raise
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка обновления товара в БД",
        ) from exc


@router.delete("/{shoe_id}")
def delete_shoe(shoe_id: int):
    if shoe_id <= 0:
        raise HTTPException(status_code=400, detail="ID должен быть положительным")
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM products WHERE id = %s", (shoe_id,))
                if cur.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Товар не найден")
        return {"deleted": shoe_id}
    except HTTPException:
        raise
    except pymysql.MySQLError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка удаления товара из БД",
        ) from exc