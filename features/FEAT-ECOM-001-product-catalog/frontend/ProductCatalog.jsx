import React, { useState, useEffect } from 'react';
import './ProductCatalog.css';

// API Configuration
const API_BASE_URL = 'http://localhost:8001/api';

// Product Catalog Main Component
const ProductCatalog = () => {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [viewMode, setViewMode] = useState('customer'); // 'customer' or 'admin'

  // Fetch categories
  useEffect(() => {
    fetchCategories();
  }, []);

  // Fetch products when filters change
  useEffect(() => {
    fetchProducts();
  }, [selectedCategory, currentPage, searchQuery]);

  const fetchCategories = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/categories`);
      const data = await response.json();
      setCategories(data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchProducts = async () => {
    setLoading(true);
    try {
      let url = `${API_BASE_URL}/products?page=${currentPage}&per_page=12`;
      
      if (selectedCategory) {
        url += `&category_id=${selectedCategory}`;
      }
      
      if (searchQuery) {
        url = `${API_BASE_URL}/products/search?q=${encodeURIComponent(searchQuery)}&page=${currentPage}&per_page=12`;
      }

      const response = await fetch(url);
      const data = await response.json();
      
      setProducts(data.products || []);
      setTotalPages(data.total_pages || 1);
    } catch (error) {
      console.error('Error fetching products:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    setCurrentPage(1);
    fetchProducts();
  };

  const formatPrice = (price, discount = 0) => {
    const discountedPrice = price * (1 - discount / 100);
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(discountedPrice);
  };

  return (
    <div className="product-catalog">
      {/* Header */}
      <header className="catalog-header">
        <h1>Product Catalog</h1>
        <div className="view-toggle">
          <button 
            className={viewMode === 'customer' ? 'active' : ''}
            onClick={() => setViewMode('customer')}
          >
            Customer View
          </button>
          <button 
            className={viewMode === 'admin' ? 'active' : ''}
            onClick={() => setViewMode('admin')}
          >
            Admin View
          </button>
        </div>
      </header>

      {/* Search and Filters */}
      <div className="catalog-controls">
        <form onSubmit={handleSearch} className="search-form">
          <input
            type="text"
            placeholder="Search products..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="search-input"
          />
          <button type="submit" className="search-button">Search</button>
        </form>

        <div className="filters">
          <select
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              setCurrentPage(1);
            }}
            className="category-filter"
          >
            <option value="">All Categories</option>
            {categories.map(category => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Products Grid */}
      {loading ? (
        <div className="loading">Loading products...</div>
      ) : (
        <>
          <div className="products-grid">
            {products.map(product => (
              <ProductCard 
                key={product.id} 
                product={product} 
                viewMode={viewMode}
              />
            ))}
          </div>

          {products.length === 0 && (
            <div className="no-products">
              No products found. Try adjusting your search or filters.
            </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="pagination">
              <button
                disabled={currentPage === 1}
                onClick={() => setCurrentPage(currentPage - 1)}
                className="pagination-button"
              >
                Previous
              </button>
              
              <span className="pagination-info">
                Page {currentPage} of {totalPages}
              </span>
              
              <button
                disabled={currentPage === totalPages}
                onClick={() => setCurrentPage(currentPage + 1)}
                className="pagination-button"
              >
                Next
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
};

// Product Card Component
const ProductCard = ({ product, viewMode }) => {
  const [showDetails, setShowDetails] = useState(false);

  const discountedPrice = product.base_price * (1 - product.discount_percentage / 100);
  const hasDiscount = product.discount_percentage > 0;

  return (
    <div className="product-card">
      {/* Product Image Placeholder */}
      <div className="product-image">
        <div className="image-placeholder">
          📦 {product.name.substring(0, 2).toUpperCase()}
        </div>
        {product.is_featured && (
          <span className="featured-badge">Featured</span>
        )}
        {hasDiscount && (
          <span className="discount-badge">-{product.discount_percentage}%</span>
        )}
      </div>

      {/* Product Info */}
      <div className="product-info">
        <h3 className="product-name">{product.name}</h3>
        {product.brand && (
          <p className="product-brand">{product.brand}</p>
        )}
        
        <div className="product-price">
          {hasDiscount ? (
            <>
              <span className="discounted-price">
                ${discountedPrice.toFixed(2)}
              </span>
              <span className="original-price">
                ${product.base_price.toFixed(2)}
              </span>
            </>
          ) : (
            <span className="price">${product.base_price.toFixed(2)}</span>
          )}
        </div>

        {viewMode === 'admin' && (
          <div className="admin-info">
            <p className="sku">SKU: {product.sku}</p>
            <p className="status">
              Status: {product.is_active ? '✅ Active' : '❌ Inactive'}
            </p>
          </div>
        )}

        <button
          className="details-button"
          onClick={() => setShowDetails(!showDetails)}
        >
          {showDetails ? 'Hide Details' : 'Show Details'}
        </button>

        {showDetails && (
          <div className="product-details">
            {product.description && (
              <p className="description">{product.description}</p>
            )}
            {product.tags && product.tags.length > 0 && (
              <div className="tags">
                {product.tags.map((tag, index) => (
                  <span key={index} className="tag">{tag}</span>
                ))}
              </div>
            )}
            {viewMode === 'admin' && (
              <div className="admin-details">
                <p>Created: {new Date(product.created_at).toLocaleDateString()}</p>
                <p>Updated: {new Date(product.updated_at).toLocaleDateString()}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ProductCatalog;