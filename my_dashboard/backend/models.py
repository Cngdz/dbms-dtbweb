from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Customer(Base):
    __tablename__ = "customers"
    customerNumber = Column(Integer, primary_key=True, index=True)
    customerName = Column(String)

class Order(Base):
    __tablename__ = "orders"
    orderNumber = Column(Integer, primary_key=True, index=True)
    orderDate = Column(Date)
    customerNumber = Column(Integer, ForeignKey("customers.customerNumber"))
    customer = relationship("Customer")

class Product(Base):
    __tablename__ = "products"
    productCode = Column(String, primary_key=True, index=True)
    productName = Column(String)
    productLine = Column(String)

class OrderDetail(Base):
    __tablename__ = "orderdetails"
    orderNumber = Column(Integer, ForeignKey("orders.orderNumber"), primary_key=True)
    productCode = Column(String, ForeignKey("products.productCode"), primary_key=True)
    quantityOrdered = Column(Integer)
    priceEach = Column(Float)
    
    order = relationship("Order")
    product = relationship("Product")