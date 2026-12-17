-- Run this first in MySQL Workbench
CREATE DATABASE IF NOT EXISTS online_store;
USE online_store;

DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
    OrderID         VARCHAR(12)    NOT NULL PRIMARY KEY,
    Date            DATE           NOT NULL,
    CustomerID      VARCHAR(10)    NOT NULL,
    Product         VARCHAR(30)    NOT NULL,
    Quantity        INT            NOT NULL,
    UnitPrice       DECIMAL(10,2)  NOT NULL,
    ShippingAddress VARCHAR(60),
    PaymentMethod   VARCHAR(20),
    OrderStatus     VARCHAR(15),
    TrackingNumber  VARCHAR(20),
    ItemsInCart     INT,
    CouponCode      VARCHAR(15),
    ReferralSource  VARCHAR(20),
    TotalPrice      DECIMAL(12,2),
    Year            INT,
    Month           INT,
    YearMonth       CHAR(7),
    Quarter         INT,
    IsRevenue       TINYINT(1),
    NetRevenue      DECIMAL(12,2),
    INDEX idx_customer (CustomerID),
    INDEX idx_date (Date),
    INDEX idx_status (OrderStatus)
);
