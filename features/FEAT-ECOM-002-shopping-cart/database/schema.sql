-- Shopping Cart Database Schema
-- Phase 5.0.2: Shopping Cart & Session Management

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Shopping Cart table
CREATE TABLE carts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_id VARCHAR(255), -- For guest users
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP + INTERVAL '30 days'),
    
    -- Constraints
    CONSTRAINT cart_user_or_session CHECK (
        (user_id IS NOT NULL AND session_id IS NULL) OR 
        (user_id IS NULL AND session_id IS NOT NULL)
    )
);

-- Cart Items table
CREATE TABLE cart_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    cart_id UUID NOT NULL REFERENCES carts(id) ON DELETE CASCADE,
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    variant_id UUID REFERENCES product_variants(id) ON DELETE CASCADE,
    quantity INTEGER NOT NULL CHECK (quantity > 0 AND quantity <= 99),
    price_snapshot DECIMAL(10,2) NOT NULL CHECK (price_snapshot >= 0),
    added_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    -- Unique constraint to prevent duplicate items
    UNIQUE(cart_id, product_id, variant_id)
);

-- Session management table
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id VARCHAR(255) UNIQUE NOT NULL,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    cart_id UUID REFERENCES carts(id) ON DELETE SET NULL,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT (CURRENT_TIMESTAMP + INTERVAL '7 days'),
    is_active BOOLEAN DEFAULT true
);

-- Indexes for performance
CREATE INDEX idx_carts_user_id ON carts(user_id);
CREATE INDEX idx_carts_session_id ON carts(session_id);
CREATE INDEX idx_carts_expires_at ON carts(expires_at);
CREATE INDEX idx_cart_items_cart_id ON cart_items(cart_id);
CREATE INDEX idx_cart_items_product_id ON cart_items(product_id);
CREATE INDEX idx_user_sessions_session_id ON user_sessions(session_id);
CREATE INDEX idx_user_sessions_user_id ON user_sessions(user_id);
CREATE INDEX idx_user_sessions_expires_at ON user_sessions(expires_at);

-- Trigger to update cart updated_at timestamp
CREATE OR REPLACE FUNCTION update_cart_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE carts SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.cart_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER cart_items_update_cart_timestamp
    AFTER INSERT OR UPDATE OR DELETE ON cart_items
    FOR EACH ROW
    EXECUTE FUNCTION update_cart_timestamp();

-- Function to clean expired carts
CREATE OR REPLACE FUNCTION cleanup_expired_carts()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM carts WHERE expires_at < CURRENT_TIMESTAMP;
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- Function to merge guest cart with user cart
CREATE OR REPLACE FUNCTION merge_carts(guest_session_id VARCHAR, target_user_id UUID)
RETURNS UUID AS $$
DECLARE
    guest_cart_id UUID;
    user_cart_id UUID;
    item_record RECORD;
BEGIN
    -- Find guest cart
    SELECT id INTO guest_cart_id FROM carts WHERE session_id = guest_session_id;
    
    IF guest_cart_id IS NULL THEN
        RETURN NULL;
    END IF;
    
    -- Find or create user cart
    SELECT id INTO user_cart_id FROM carts WHERE user_id = target_user_id;
    
    IF user_cart_id IS NULL THEN
        INSERT INTO carts (user_id) VALUES (target_user_id) RETURNING id INTO user_cart_id;
    END IF;
    
    -- Merge cart items
    FOR item_record IN 
        SELECT product_id, variant_id, quantity, price_snapshot 
        FROM cart_items 
        WHERE cart_id = guest_cart_id
    LOOP
        INSERT INTO cart_items (cart_id, product_id, variant_id, quantity, price_snapshot)
        VALUES (user_cart_id, item_record.product_id, item_record.variant_id, 
                item_record.quantity, item_record.price_snapshot)
        ON CONFLICT (cart_id, product_id, variant_id) 
        DO UPDATE SET 
            quantity = cart_items.quantity + EXCLUDED.quantity,
            price_snapshot = EXCLUDED.price_snapshot;
    END LOOP;
    
    -- Delete guest cart
    DELETE FROM carts WHERE id = guest_cart_id;
    
    RETURN user_cart_id;
END;
$$ LANGUAGE plpgsql;

-- Sample data for testing
INSERT INTO carts (id, user_id) VALUES 
    ('550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440000');

INSERT INTO cart_items (cart_id, product_id, quantity, price_snapshot) VALUES
    ('550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440010', 2, 29.99),
    ('550e8400-e29b-41d4-a716-446655440001', '550e8400-e29b-41d4-a716-446655440011', 1, 49.99);