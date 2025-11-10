from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from enum import Enum

# Инициализация приложения
app = FastAPI(
    title="Pizza API",
    version="1.0.0",
    description="Simple CRUD API for pizza orders without database",
    docs_url="/"
)

# Модели данных
class PizzaSize(str, Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"

class OrderStatus(str, Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    BAKING = "baking"
    READY = "ready"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class Pizza(BaseModel):
    id: int
    name: str
    description: str
    price: float
    size: PizzaSize
    ingredients: List[str]

class OrderItem(BaseModel):
    pizza_id: int
    quantity: int
    price: float

class Order(BaseModel):
    id: int
    customer_name: str
    customer_phone: str
    items: List[OrderItem]
    total_amount: float
    status: OrderStatus

class OrderUpdate(BaseModel):
    status: OrderStatus

class OrderItemRequest(BaseModel):
    pizza_id: int
    quantity: int = 1

class CreateOrderRequest(BaseModel):
    customer_name: str
    customer_phone: str
    items: List[OrderItemRequest]

# Инициализация данных в памяти
pizzas_db = [
    Pizza(
        id=1,
        name="Маргарита",
        description="Классическая пицца с томатным соусом и моцареллой",
        price=450.0,
        size=PizzaSize.MEDIUM,
        ingredients=["томатный соус", "моцарелла", "базилик"]
    ),
    Pizza(
        id=2,
        name="Пепперони",
        description="Острая пицца с пепперони и сыром",
        price=550.0,
        size=PizzaSize.MEDIUM,
        ingredients=["томатный соус", "моцарелла", "пепперони"]
    ),
    Pizza(
        id=3,
        name="Четыре сыра",
        description="Пицца с четырьмя видами сыра",
        price=600.0,
        size=PizzaSize.MEDIUM,
        ingredients=["моцарелла", "горгонзола", "пармезан", "рикотта"]
    ),
    Pizza(
        id=4,
        name="Гавайская",
        description="Пицца с ветчиной и ананасами",
        price=580.0,
        size=PizzaSize.MEDIUM,
        ingredients=["томатный соус", "моцарелла", "ветчина", "ананасы"]
    ),
    Pizza(
        id=5,
        name="Мясная",
        description="Пицца с различными видами мяса",
        price=650.0,
        size=PizzaSize.MEDIUM,
        ingredients=["томатный соус", "моцарелла", "пепперони", "ветчина", "бекон"]
    )
]

orders_db = [
    Order(
        id=1,
        customer_name="Иван Иванов",
        customer_phone="+79123456789",
        items=[
            OrderItem(pizza_id=1, quantity=1, price=450.0),
            OrderItem(pizza_id=2, quantity=1, price=550.0)
        ],
        total_amount=1000.0,
        status=OrderStatus.PREPARING
    ),
    Order(
        id=2,
        customer_name="Петр Петров",
        customer_phone="+79123456780",
        items=[
            OrderItem(pizza_id=3, quantity=2, price=1200.0)
        ],
        total_amount=1200.0,
        status=OrderStatus.READY
    ),
    Order(
        id=3,
        customer_name="Мария Сидорова",
        customer_phone="+79123456781",
        items=[
            OrderItem(pizza_id=4, quantity=1, price=580.0),
            OrderItem(pizza_id=5, quantity=1, price=650.0)
        ],
        total_amount=1230.0,
        status=OrderStatus.DELIVERED
    )
]

# Счетчики для генерации ID
next_order_id = 4

# API для пицц
@app.get("/pizzas", response_model=List[Pizza], tags=["Pizzas"])
async def get_all_pizzas():
    """Получить все пиццы"""
    return pizzas_db

@app.get("/pizzas/{pizza_id}", response_model=Pizza, tags=["Pizzas"])
async def get_pizza_by_id(pizza_id: int):
    """Получить пиццу по ID"""
    pizza = next((pizza for pizza in pizzas_db if pizza.id == pizza_id), None)
    if pizza is None:
        raise HTTPException(status_code=404, detail="Пицца не найдена")
    return pizza

# API для заказов
@app.get("/orders", response_model=List[Order], tags=["Orders"])
async def get_all_orders():
    """Получить все заказы"""
    return orders_db

@app.get("/orders/{order_id}", response_model=Order, tags=["Orders"])
async def get_order_by_id(order_id: int):
    """Получить заказ по ID"""
    order = next((order for order in orders_db if order.id == order_id), None)
    if order is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return order

@app.delete("/orders/{order_id}", tags=["Orders"])
async def delete_order(order_id: int):
    """Удалить заказ"""
    global orders_db
    order_index = next((index for index, order in enumerate(orders_db) if order.id == order_id), None)
    
    if order_index is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    deleted_order = orders_db.pop(order_index)
    return {"message": f"Заказ {order_id} удален", "deleted_order": deleted_order}

@app.patch("/orders/{order_id}", response_model=Order, tags=["Orders"])
async def update_order_status(order_id: int, order_update: OrderUpdate):
    """Изменить статус заказа"""
    order = next((order for order in orders_db if order.id == order_id), None)
    
    if order is None:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    order.status = order_update.status
    return order

@app.post("/orders", response_model=Order, tags=["Orders"])
async def create_order(order_data: CreateOrderRequest):
    """Создать новый заказ"""
    global next_order_id
    
    # Валидация и расчет заказа
    order_items = []
    total_amount = 0.0
    
    for item in order_data.items:
        pizza = next((p for p in pizzas_db if p.id == item.pizza_id), None)
        if pizza is None:
            raise HTTPException(status_code=404, detail=f"Пицца с ID {item.pizza_id} не найдена")
        
        if item.quantity <= 0:
            raise HTTPException(status_code=400, detail="Количество пицц должно быть больше 0")
        
        item_total = pizza.price * item.quantity
        order_items.append(OrderItem(
            pizza_id=item.pizza_id,
            quantity=item.quantity,
            price=item_total
        ))
        total_amount += item_total
    
    # Создание нового заказа
    new_order = Order(
        id=next_order_id,
        customer_name=order_data.customer_name,
        customer_phone=order_data.customer_phone,
        items=order_items,
        total_amount=total_amount,
        status=OrderStatus.PENDING
    )
    
    orders_db.append(new_order)
    next_order_id += 1
    
    return new_order

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Pizza API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)