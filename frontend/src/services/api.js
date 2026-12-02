
const API_BASE_URL = "http://127.0.0.1:8001/api";

// Common API request handler
async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    credentials: "include",
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.error || `Request failed: ${response.status}`
    );
  }

  return data;
}

// PRODUCTS
export function getProducts() {
  return apiRequest("/products/");
}

export function getProduct(id) {
  return apiRequest(`/products/${id}/`);
}

// CATEGORIES
export function getCategories() {
  return apiRequest("/categories/");
}

// SHOPPING CART
export function getCart() {
  return apiRequest("/cart/");
}

export function addToCart(productId, quantity = 1) {
  return apiRequest("/cart/add/", {
    method: "POST",
    body: JSON.stringify({
      product_id: productId,
      quantity,
    }),
  });
}

export function updateCartItem(itemId, quantity) {
  return apiRequest(`/cart/update/${itemId}/`, {
    method: "PATCH",
    body: JSON.stringify({ quantity }),
  });
}

export function removeCartItem(itemId) {
  return apiRequest(`/cart/remove/${itemId}/`, {
    method: "DELETE",
  });
}

// CHECKOUT
export function checkout(orderData) {
  return apiRequest("/checkout/", {
    method: "POST",
    body: JSON.stringify(orderData),
  });
}

// CUSTOMER ENQUIRIES
export function submitEnquiry(enquiryData) {
  return apiRequest("/enquiries/", {
    method: "POST",
    body: JSON.stringify(enquiryData),
  });
}
