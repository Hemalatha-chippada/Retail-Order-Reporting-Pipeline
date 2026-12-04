CREATE DATABASE IF NOT EXISTS retail_etl CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;
USE retail_etl;
CREATE TABLE IF NOT EXISTS clean_order_lines (
 line_id VARCHAR(128) PRIMARY KEY, order_id VARCHAR(128) NOT NULL,
 order_date DATE NOT NULL, updated_at DATETIME NOT NULL,
 customer_id VARCHAR(128) NOT NULL, region VARCHAR(16) NOT NULL,
 sales_channel VARCHAR(16) NOT NULL, sku VARCHAR(128) NOT NULL,
 category VARCHAR(128) NOT NULL, quantity INT NOT NULL,
 unit_price_paise BIGINT NOT NULL, discount_pct INT NOT NULL,
 order_status VARCHAR(16) NOT NULL, payment_method VARCHAR(128) NOT NULL,
 warehouse_code VARCHAR(128) NOT NULL, source_row INT NOT NULL UNIQUE,
 gross_paise BIGINT NOT NULL, net_paise BIGINT NOT NULL,
 recognized_sales_paise BIGINT NOT NULL, order_month CHAR(7) NOT NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS row_audit (
 source_row INT PRIMARY KEY, reason VARCHAR(40) NOT NULL,
 line_id TEXT NOT NULL, order_id TEXT NOT NULL, order_date TEXT NOT NULL,
 updated_at TEXT NOT NULL, customer_id TEXT NOT NULL, region TEXT NOT NULL,
 sales_channel TEXT NOT NULL, sku TEXT NOT NULL, category TEXT NOT NULL,
 quantity TEXT NOT NULL, unit_price TEXT NOT NULL, discount_pct TEXT NOT NULL,
 order_status TEXT NOT NULL, payment_method TEXT NOT NULL, warehouse_code TEXT NOT NULL
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS monthly_sales (
 order_month CHAR(7) NOT NULL, region VARCHAR(16) NOT NULL,
 sales_channel VARCHAR(16) NOT NULL, line_count INT NOT NULL,
 delivered_lines INT NOT NULL, delivered_units BIGINT NOT NULL,
 net_sales_paise BIGINT NOT NULL,
 PRIMARY KEY (order_month, region, sales_channel)
) ENGINE=InnoDB;
