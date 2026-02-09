-- Product Catalog Database Schema
-- E-commerce Product Management System

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Categories table
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    parent_id UUID REFERENCES categories(id) ON DELETE CASCADE,
    slug VARCHAR(100) UNIQUE NOT NULL,
    display_order INTEGER DEFAULT 0,
    description TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category_id UUID REFERENCES categories(id) ON DELETE SET NULL,
    brand VARCHAR(100),
    base_price DECIMAL(10,2) NOT NULL,
    discount_percentage INTEGER DEFAULT 0 CHECK (discount_percentage >= 0 AND discount_percentage <= 100),
    sku VARCHAR(50) UNIQUE NOT NULL,
    weight DECIMAL(8,2),
    dimensions JSONB, -- {width, height, depth}
    tags TEXT[],
    meta_title VARCHAR(200),
    meta_description TEXT,
    is_active BOOLEAN DEFAULT true,
    is_featured BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product variants table
CREATE TABLE product_variants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    sku VARCHAR(50) UNIQUE NOT NULL,
    attributes JSONB NOT NULL, -- {size: "L", color: "red"}
    stock_quantity INTEGER DEFAULT 0,
    price_adjustment DECIMAL(10,2) DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product images table
CREATE TABLE product_images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    image_url VARCHAR(500) NOT NULL,
    alt_text VARCHAR(200),
    display_order INTEGER DEFAULT 0,
    is_primary BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inventory tracking table
CREATE TABLE inventory_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    product_variant_id UUID REFERENCES product_variants(id) ON DELETE CASCADE,
    change_type VARCHAR(20) NOT NULL, -- 'restock', 'sale', 'adjustment', 'return'
    quantity_change INTEGER NOT NULL,
    previous_quantity INTEGER NOT NULL,
    new_quantity INTEGER NOT NULL,
    reason TEXT,
    created_by UUID, -- Reference to users table
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product search index (for full-text search)
CREATE INDEX idx_products_search ON products USING gin(to_tsvector('english', name || ' ' || COALESCE(description, '')));

-- Performance indexes
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_brand ON products(brand);
CREATE INDEX idx_products_active ON products(is_active);
CREATE INDEX idx_products_featured ON products(is_featured);
CREATE INDEX idx_products_price ON products(base_price);
CREATE INDEX idx_categories_parent ON categories(parent_id);
CREATE INDEX idx_categories_slug ON categories(slug);
CREATE INDEX idx_product_variants_product ON product_variants(product_id);
CREATE INDEX idx_product_variants_sku ON product_variants(sku);
CREATE INDEX idx_product_images_product ON product_images(product_id);

-- Triggers for updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_categories_updated_at BEFORE UPDATE ON categories
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_product_variants_updated_at BEFORE UPDATE ON product_variants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Sample data
INSERT INTO categories (name, slug, description) VALUES
('Electronics', 'electronics', 'Electronic devices and gadgets'),
('Clothing', 'clothing', 'Fashion and apparel'),
('Books', 'books', 'Books and literature'),
('Home & Garden', 'home-garden', 'Home improvement and gardening');

INSERT INTO categories (name, parent_id, slug, description) VALUES
('Smartphones', (SELECT id FROM categories WHERE slug = 'electronics'), 'smartphones', 'Mobile phones and accessories'),
('Laptops', (SELECT id FROM categories WHERE slug = 'electronics'), 'laptops', 'Laptop computers'),
('Men''s Clothing', (SELECT id FROM categories WHERE slug = 'clothing'), 'mens-clothing', 'Clothing for men'),
('Women''s Clothing', (SELECT id FROM categories WHERE slug = 'clothing'), 'womens-clothing', 'Clothing for women');

-- Sample products
INSERT INTO products (name, description, category_id, brand, base_price, sku) VALUES
('iPhone 15 Pro', 'Latest iPhone with advanced features', 
 (SELECT id FROM categories WHERE slug = 'smartphones'), 'Apple', 999.00, 'IPHONE15PRO'),
('MacBook Pro 16"', 'Professional laptop for developers and creators',
 (SELECT id FROM categories WHERE slug = 'laptops'), 'Apple', 2499.00, 'MBP16M3'),
('Samsung Galaxy S24', 'Android flagship smartphone',
 (SELECT id FROM categories WHERE slug = 'smartphones'), 'Samsung', 899.00, 'GALAXYS24'),
('Classic T-Shirt', 'Comfortable cotton t-shirt',
 (SELECT id FROM categories WHERE slug = 'mens-clothing'), 'BasicWear', 29.99, 'TSHIRT001');

-- Sample product variants
INSERT INTO product_variants (product_id, sku, attributes, stock_quantity) VALUES
((SELECT id FROM products WHERE sku = 'IPHONE15PRO'), 'IPHONE15PRO-128-BLACK', '{"storage": "128GB", "color": "Black"}', 50),
((SELECT id FROM products WHERE sku = 'IPHONE15PRO'), 'IPHONE15PRO-256-BLUE', '{"storage": "256GB", "color": "Blue"}', 30),
((SELECT id FROM products WHERE sku = 'TSHIRT001'), 'TSHIRT001-M-RED', '{"size": "M", "color": "Red"}', 100),
((SELECT id FROM products WHERE sku = 'TSHIRT001'), 'TSHIRT001-L-BLUE', '{"size": "L", "color": "Blue"}', 75);

COMMENT ON DATABASE visionos IS 'Vision OS E-commerce Product Catalog Database';