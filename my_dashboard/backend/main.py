from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import get_db
import models

app = FastAPI()

@app.get("/api/statistics")
def get_statistics(
    start_date: str = None, 
    end_date: str = None, 
    db: Session = Depends(get_db)
):
    query = db.query(
        models.Customer.customerName,
        models.Order.orderDate,
        models.Product.productName,
        models.Product.productLine,
        models.OrderDetail.quantityOrdered,
        models.OrderDetail.priceEach
    ).join(models.Order, models.OrderDetail.orderNumber == models.Order.orderNumber)\
     .join(models.Customer, models.Order.customerNumber == models.Customer.customerNumber)\
     .join(models.Product, models.OrderDetail.productCode == models.Product.productCode)

    # Thêm bộ lọc thời gian nếu có
    if start_date:
        query = query.filter(models.Order.orderDate >= start_date)
    if end_date:
        query = query.filter(models.Order.orderDate <= end_date)

    results = query.all()

    # Tính doanh thu và format JSON
    data = []
    for row in results:
        data.append({
            "customerName": row.customerName,
            "orderDate": row.orderDate,
            "productName": row.productName,
            "productLine": row.productLine,
            "quantity": row.quantityOrdered,
            "revenue": row.quantityOrdered * row.priceEach
        })
    return {"data": data}