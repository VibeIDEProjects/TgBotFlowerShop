import { getInitData } from "./telegram";

// undefined (локальный `npm run dev`) → бьёмся в localhost:8000
// "" (прод-сборка за reverse-proxy) → тот же origin, запросы идут на /api
const API_BASE = (import.meta as any).env?.VITE_API_BASE ?? "http://localhost:8000";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(API_BASE + path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: "tma " + getInitData(),
      ...(options.headers || {}),
    },
  });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new Error((detail as any).detail || `Ошибка ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export interface Product {
  id: number;
  sku: string;
  title: string;
  description: string;
  category: string;
  image_url: string;
  price: number;
  stock: number;
}

export interface CartItem {
  product_id: number;
  title: string;
  price: number;
  image_url: string;
  quantity: number;
  line_total: number;
}
export interface Cart { items: CartItem[]; total: number; }

export interface Order {
  id: number; status: string; total: number;
  recipient: string; phone: string; address: string; comment: string;
  created_at: string;
  items: { title: string; price: number; quantity: number }[];
}

export const api = {
  categories: () => request<string[]>("/api/catalog/categories"),
  products: (category?: string) =>
    request<Product[]>("/api/catalog" + (category ? `?category=${encodeURIComponent(category)}` : "")),
  getCart: () => request<Cart>("/api/cart"),
  addToCart: (product_id: number, quantity: number) =>
    request<Cart>("/api/cart/items", { method: "POST", body: JSON.stringify({ product_id, quantity }) }),
  removeFromCart: (product_id: number) =>
    request<Cart>(`/api/cart/items/${product_id}`, { method: "DELETE" }),
  checkout: (body: { recipient: string; phone: string; address: string; comment: string }) =>
    request<{ order: Order; payment_url: string; payment_id: string }>(
      "/api/checkout", { method: "POST", body: JSON.stringify(body) }),
  orders: () => request<Order[]>("/api/account/orders"),
  me: () => request<{ first_name: string; username: string; phone: string }>("/api/account/me"),
};
