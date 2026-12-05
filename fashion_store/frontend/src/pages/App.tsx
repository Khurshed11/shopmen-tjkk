import { useEffect, useMemo, useState } from 'react';
import { ArrowRight, Heart, Search, ShoppingBag, SlidersHorizontal, X, QrCode } from 'lucide-react';
import { QRCodeSVG } from 'qrcode.react';
import { createOrder, getProducts } from '../services/api';
import type { Product, Variant } from '../types';

type CartLine = { product: Product; variant: Variant; quantity: number };
export default function App() {
  const [products, setProducts] = useState<Product[]>([]);
  const botUsername = (import.meta.env.VITE_TELEGRAM_BOT_USERNAME || '').replace(/^@/, '').trim();
  const telegramEntryUrl = botUsername ? `https://t.me/${botUsername}?startapp` : ''; 
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<Product | null>(null);
  const [variant, setVariant] = useState<Variant | null>(null);
  const [cart, setCart] = useState<CartLine[]>([]);
  const [showCart, setShowCart] = useState(false);
  const [favorites, setFavorites] = useState<number[]>([]);
  const [checkout, setCheckout] = useState({ phone: '', country: 'Таджикистан', city: '', address: '', comment: '' });
  const [orderMessage, setOrderMessage] = useState('');
  const [ordering, setOrdering] = useState(false);
  useEffect(() => { getProducts().then(setProducts).catch(e => setError(e.message)).finally(() => setLoading(false)); }, []);
  const filtered = useMemo(() => products.filter(p => p.name.toLowerCase().includes(query.toLowerCase())), [products, query]);
  const add = () => { if (!selected || !variant) return; setCart(old => { const found = old.find(x => x.product.id === selected.id && x.variant.id === variant.id); if (found) return old.map(x => x === found ? { ...x, quantity: Math.min(x.quantity + 1, variant.stock) } : x); return [...old, { product: selected, variant, quantity: 1 }]; }); setSelected(null); setVariant(null); };
  const total = cart.reduce((sum, x) => sum + Number(x.product.price) * x.quantity, 0);
  const submitOrder = async () => {
    if (!cart.length || !checkout.phone || !checkout.city) return;
    setOrdering(true); setOrderMessage('');
    try { const result = await createOrder({ items: cart.map(x => ({ variant_id: x.variant.id, quantity: x.quantity })), phone: checkout.phone, country: checkout.country, city: checkout.city, address: checkout.address, comment: checkout.comment, delivery_method: checkout.address ? 'DELIVERY' : 'PICKUP', delivery_fee: '0' }); setOrderMessage(`Заказ ${result.order_number} оформлен. Оплата при получении согласовывается с магазином.`); setCart([]); }
    catch (e) { setOrderMessage(e instanceof Error ? e.message : 'Ошибка оформления заказа'); }
    finally { setOrdering(false); }
  };
  return <main className="shell">
    <header className="topbar"><div className="brand">ATELIER<span>.</span></div><button className="iconbtn" onClick={() => setShowCart(true)} aria-label="Корзина"><ShoppingBag size={20}/><i>{cart.length}</i></button></header>
    <section className="hero"><div className="hero-copy"><p className="eyebrow">THE NEW COLLECTION</p><h1>Стиль начинается<br/>с деталей.</h1><p className="hero-sub">Подборка вещей, которые говорят за вас.</p><a href="#catalog">Смотреть коллекцию <ArrowRight size={15}/></a></div><div className="hero-image"/></section>
    <section className="qr-invite"><div className="qr-copy"><p className="eyebrow">SHOP ANYTIME</p><h2>Магазин всегда под рукой</h2><p>Отсканируйте QR-код камерой телефона, чтобы перейти в Telegram и открыть наш магазин.</p><span><QrCode size={16}/> Работает с камерой iPhone и Android</span></div><div className="qr-frame">{telegramEntryUrl ? <QRCodeSVG value={telegramEntryUrl} size={176} level="H" includeMargin={true} title="Открыть магазин в Telegram"/> : <div className="qr-placeholder"><QrCode size={42}/><small>QR-код появится после настройки имени Telegram-бота</small></div>}<small>{botUsername ? `@${botUsername}` : 'Telegram Mini App'}</small></div></section>
    <section id="catalog" className="catalog-head"><div><p className="eyebrow">CURATED FOR YOU</p><h2>Новая коллекция</h2></div><span>{products.length} ITEMS</span></section>
    <div className="searchbar"><Search size={17}/><input value={query} onChange={e => setQuery(e.target.value)} placeholder="Найти вещь..."/><SlidersHorizontal size={17}/></div>
    {loading && <div className="notice">Загружаем коллекцию…</div>}{error && <div className="notice error">{error}. Проверьте подключение к серверу.</div>}
    {!loading && !error && filtered.length === 0 && <div className="notice">Пока нет опубликованных товаров.</div>}
    <section className="grid-products">{filtered.map((p, i) => <article className="product" key={p.id}><div className="product-photo" onClick={() => { setSelected(p); setVariant(p.variants.find(v => v.stock > 0) || null); }}><img src={p.images[0] || `https://images.unsplash.com/photo-${i % 2 ? '1529139574466-a303027c1d8b' : '1515886657613-9f3515b0c78f'}?auto=format&fit=crop&w=700&q=80`} alt={p.name}/><button className="heart" onClick={e => {e.stopPropagation();setFavorites(v => v.includes(p.id) ? v.filter(x => x !== p.id) : [...v,p.id]);}}><Heart size={17} fill={favorites.includes(p.id) ? 'currentColor' : 'none'}/></button></div><div className="product-meta"><div><h3>{p.name}</h3><p>{p.material || 'Новая коллекция'}</p></div><strong>{p.price} {p.currency}</strong></div></article>)}</section>
    <footer><div className="brand">ATELIER<span>.</span></div><p>Современная одежда. Продуманный выбор.</p><small>© {new Date().getFullYear()} ATELIER</small></footer>
    {selected && <div className="overlay" onClick={() => setSelected(null)}><section className="drawer" onClick={e => e.stopPropagation()}><button className="close" onClick={() => setSelected(null)}><X/></button><img className="detail-image" src={selected.images[0] || ''} alt={selected.name}/><p className="eyebrow">PRODUCT DETAILS</p><h2>{selected.name}</h2><p>{selected.description}</p><strong className="detail-price">{selected.price} {selected.currency}</strong><h4>Размер · Цвет</h4><div className="variants">{selected.variants.map(v => <button disabled={v.stock < 1} className={variant?.id === v.id ? 'chosen' : ''} key={v.id} onClick={() => setVariant(v)}>{v.size} / {v.color}{v.stock < 1 ? ' · Нет' : ''}</button>)}</div><button className="primary" disabled={!variant} onClick={add}>Добавить в корзину</button></section></div>}
    {showCart && <div className="overlay" onClick={() => setShowCart(false)}><section className="drawer" onClick={e => e.stopPropagation()}><button className="close" onClick={() => setShowCart(false)}><X/></button><p className="eyebrow">YOUR SELECTION</p><h2>Корзина</h2>{cart.length === 0 ? <p>В корзине пока пусто.</p> : cart.map(x => <div className="cartline" key={x.variant.id}><div><b>{x.product.name}</b><p>{x.variant.size} · {x.variant.color} · {x.quantity} шт.</p></div><strong>{(Number(x.product.price) * x.quantity).toFixed(2)} {x.product.currency}</strong></div>)}<div className="cart-total"><span>Итого</span><b>{total.toFixed(2)} {cart[0]?.product.currency || 'TJS'}</b></div>{cart.length > 0 && <div className="checkout"><h3>Оформление заказа</h3><input placeholder="Телефон" value={checkout.phone} onChange={e => setCheckout(v => ({...v, phone:e.target.value}))}/><input placeholder="Страна" value={checkout.country} onChange={e => setCheckout(v => ({...v, country:e.target.value}))}/><input placeholder="Город" value={checkout.city} onChange={e => setCheckout(v => ({...v, city:e.target.value}))}/><input placeholder="Адрес (если нужна доставка)" value={checkout.address} onChange={e => setCheckout(v => ({...v, address:e.target.value}))}/><textarea placeholder="Комментарий к заказу" value={checkout.comment} onChange={e => setCheckout(v => ({...v, comment:e.target.value}))}/><button className="primary" disabled={ordering || !checkout.phone || !checkout.city} onClick={submitOrder}>{ordering ? 'Отправляем…' : 'Подтвердить заказ'}</button></div>}{orderMessage && <p className="notice">{orderMessage}</p>}<p className="muted">Онлайн-оплата пока не подключена. Заказ создаётся без списания денег.</p></section></div>}
  </main>;
}
