import type { Product } from '../types';
const API = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
function initData() { return (window as any).Telegram?.WebApp?.initData || ''; }
export async function getProducts(): Promise<Product[]> {
  const r = await fetch(`${API}/products`); if (!r.ok) throw new Error('Не удалось загрузить каталог'); return r.json();
}
export async function createOrder(data: unknown) {
  const r = await fetch(`${API}/orders`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Telegram-Init-Data': initData() }, body: JSON.stringify(data) });
  const body = await r.json(); if (!r.ok) throw new Error(body.detail || 'Не удалось оформить заказ'); return body;
}
export async function adminProducts(data: unknown) {
  const r = await fetch(`${API}/admin/products`, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Telegram-Init-Data': initData() }, body: JSON.stringify(data) });
  const body = await r.json(); if (!r.ok) throw new Error(body.detail || 'Нет доступа или ошибка сохранения'); return body;
}
