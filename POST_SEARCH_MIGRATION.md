# POST Search Endpoints Migration Guide

## Overview

This document outlines the new POST search endpoints added to improve handling of complex queries, long search terms, and sensitive data that shouldn't appear in URLs.

## New POST Endpoints

### Product Search

#### 1. Advanced Product Search
```
POST /api/v1/products/search
```

**Request Body:**
```json
{
  "search": "string (optional, max 500 chars)",
  "category_id": "integer (optional)",
  "min_price": "number (optional, >= 0)",
  "max_price": "number (optional, >= 0)",
  "in_stock": "boolean (optional)",
  "sort_by": "string (default: 'created_at')",
  "sort_order": "asc|desc (default: 'desc')",
  "skip": "integer (default: 0, >= 0)",
  "limit": "integer (default: 20, 1-100)"
}
```

**Use Cases:**
- Complex product filtering with multiple criteria
- Long search terms that might exceed URL limits
- Search bars with advanced filtering options
- Product catalog with faceted search

**Advantages over GET:**
- No URL length limitations
- Better handling of special characters and international text
- Cleaner request structure for complex filters
- More secure for sensitive search terms

---

#### 2. Quick Product Search
```
POST /api/v1/products/quick-search
```

**Request Body:**
```json
{
  "q": "string (required, 1-500 chars)",
  "skip": "integer (default: 0, >= 0)",
  "limit": "integer (default: 20, 1-100)"
}
```

**Use Cases:**
- Simple search bars with potentially long queries
- Mobile app search functionality
- Autocomplete search features
- International text search with special characters

---

### Order Search

#### 3. Order Search (User & Admin)
```
POST /api/v1/orders/search
```

**Request Body:**
```json
{
  "status": "pending|processing|shipped|delivered|cancelled (optional)",
  "sort_by": "string (default: 'created_at')",
  "sort_order": "asc|desc (default: 'desc')",
  "skip": "integer (default: 0, >= 0)",
  "limit": "integer (default: 20, 1-100)"
}
```

**Access Control:**
- **Regular Users**: Can only search their own orders
- **Admin Users**: Can search all orders (scope automatically set to "all")

**Use Cases:**
- Customer order history pages
- Admin dashboard order management
- Order status filtering
- Customer service order lookup

**Security Benefits:**
- Sensitive order data never appears in URLs
- Better for complex filtering in admin dashboards
- Enhanced audit trail for admin operations

---

#### 4. Admin Advanced Order Search
```
POST /api/v1/orders/admin/search
```

**Request Body:**
```json
{
  "status": "pending|processing|shipped|delivered|cancelled (optional)",
  "user_id": "integer (optional, >= 1)",
  "sort_by": "string (default: 'created_at')",
  "sort_order": "asc|desc (default: 'desc')",
  "skip": "integer (default: 0, >= 0)",
  "limit": "integer (default: 20, 1-100)"
}
```

**Authorization Required:** Admin role only

**Use Cases:**
- Business intelligence and analytics
- Customer service investigations
- Revenue analysis by status/timeframe
- Inventory and fulfillment tracking
- User-specific order management

---

## Migration Strategy

### For Frontend Applications

1. **Search Forms**: Update to submit JSON instead of URL parameters
2. **Filter Components**: Use structured JSON for complex filters
3. **Admin Dashboards**: Switch to POST for order management
4. **Mobile Apps**: Update HTTP client to use POST for search

**Example Migration:**

**Before (GET):**
```javascript
const params = new URLSearchParams({
  search: 'smartphone with long description',
  category_id: '1',
  min_price: '100',
  max_price: '1000',
  in_stock: 'true',
  sort_by: 'price',
  sort_order: 'asc'
});

fetch(`/api/v1/products/?${params}`)
```

**After (POST):**
```javascript
const searchData = {
  search: 'smartphone with long description',
  category_id: 1,
  min_price: 100,
  max_price: 1000,
  in_stock: true,
  sort_by: 'price',
  sort_order: 'asc'
};

fetch('/api/v1/products/search', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(searchData)
})
```

### For API Clients

1. **Update HTTP Method**: Change from GET to POST
2. **Request Headers**: Add `Content-Type: application/json`
3. **Request Body**: Move query parameters to JSON body
4. **Error Handling**: Update for 422 validation errors

### Backward Compatibility

- **GET endpoints have been removed** - no backward compatibility
- **POST endpoints provide identical functionality** with enhanced security
- **Same business logic** guarantees result consistency
- **Immediate migration required** - all clients must use POST endpoints

## Response Format

All POST search endpoints return the same unified response format:

```json
{
  "success": true,
  "code": 200,
  "message": "搜索成功",
  "data": {
    "items": [...],
    "total": 123,
    "page": 1,
    "page_size": 20
  },
  "timestamp": "2025-01-30T10:00:00.000000",
  "request_id": "abc12345"
}
```

## Testing

Comprehensive test suite included in `tests/test_post_search.py`:

- ✅ Basic search functionality
- ✅ Complex filtering scenarios
- ✅ Pagination validation
- ✅ Input validation and error handling
- ✅ Authentication and authorization
- ✅ GET vs POST consistency verification
- ✅ Admin-specific functionality

Run tests with:
```bash
python -m pytest tests/test_post_search.py -v
```

## OpenAPI Documentation

The new POST endpoints are automatically documented in Swagger UI:
- Access at: `http://localhost:9099/docs`
- Interactive testing with request bodies
- Clear parameter descriptions and examples
- Authentication integration

## Benefits Summary

### Technical Benefits
- ✅ **No URL Length Limits**: Handle complex searches without browser constraints
- ✅ **Better Character Support**: Improved handling of international text and special characters
- ✅ **Structured Data**: Cleaner request format for complex filtering
- ✅ **Enhanced Security**: Sensitive data not exposed in URLs or browser history

### Business Benefits
- ✅ **Advanced Search**: Support for complex product discovery
- ✅ **Business Intelligence**: Enhanced admin analytics capabilities
- ✅ **Customer Experience**: Better search performance and reliability
- ✅ **Developer Experience**: Cleaner API design and better documentation

### Operational Benefits
- ✅ **Audit Trail**: Better logging for admin operations
- ✅ **Performance**: Optimized database queries for complex filters
- ✅ **Scalability**: Easier to add new search parameters
- ✅ **Maintainability**: Cleaner code structure and comprehensive testing

## Future Considerations

1. **Deprecation Timeline**: Plan to phase out GET endpoints after client migration
2. **Rate Limiting**: Consider different limits for GET vs POST endpoints
3. **Caching Strategy**: Implement appropriate caching for complex search results
4. **Analytics**: Track search patterns to optimize performance
5. **Monitoring**: Add specific metrics for POST search endpoints

## Support

For questions or issues with the new POST search endpoints:
- Check the comprehensive test suite for usage examples
- Review the OpenAPI documentation at `/docs`
- Refer to the existing GET endpoints for comparison
- Contact the development team for specific migration assistance