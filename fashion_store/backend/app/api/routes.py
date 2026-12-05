import secrets
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.database.session import get_db
from app.models import User, Product, ProductImage, ProductVariant, Order, OrderItem, Category
from app.schemas.catalog import ProductCreate
from app.security.dependencies import current_telegram_user, current_admin, require_roles

router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "ok"}

@router.post("/auth/telegram")
async def telegram_login(user_data=Depends(current_telegram_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.telegram_id == int(user_data["id"])))
    user = result.scalar_one_or_none()
    if not user:
        user = User(telegram_id=int(user_data["id"]), first_name=user_data.get("first_name", ""), username=user_data.get("username"))
        db.add(user)
    else:
        user.first_name = user_data.get("first_name", user.first_name)
        user.username = user_data.get("username", user.username)
    await db.commit()
    return {"id": user.id, "telegram_id": user.telegram_id, "first_name": user.first_name}

@router.get("/categories")
async def categories(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Category).where(Category.is_active.is_(True)).order_by(Category.name))).scalars().all()
    return [{"id": x.id, "name": x.name, "image_url": x.image_url} for x in rows]

@router.get("/products")
async def products(q: str | None = None, category_id: int | None = None, limit: int = Query(24, ge=1, le=100), offset: int = Query(0, ge=0), db: AsyncSession = Depends(get_db)):
    stmt = select(Product).options(selectinload(Product.images), selectinload(Product.variants)).where(Product.is_published.is_(True), Product.is_archived.is_(False))
    if q:
        stmt = stmt.where(Product.name.ilike(f"%{q[:80]}%"))
    if category_id:
        stmt = stmt.where(Product.category_id == category_id)
    rows = (await db.execute(stmt.order_by(Product.created_at.desc()).limit(limit).offset(offset))).scalars().all()
    return [{"id": p.id, "name": p.name, "description": p.description, "sku": p.sku, "price": str(p.price), "old_price": str(p.old_price) if p.old_price is not None else None, "currency": p.currency, "material": p.material, "images": [i.image_url for i in sorted(p.images, key=lambda z: z.sort_order)], "variants": [{"id": v.id, "size": v.size, "color": v.color, "stock": v.stock} for v in p.variants]} for p in rows]

@router.get("/products/{product_id}")
async def product_detail(product_id: int, db: AsyncSession = Depends(get_db)):
    p = (await db.execute(select(Product).options(selectinload(Product.images), selectinload(Product.variants)).where(Product.id == product_id, Product.is_published.is_(True), Product.is_archived.is_(False)))).scalar_one_or_none()
    if not p:
        raise HTTPException(404, "Product not found")
    return {"id": p.id, "name": p.name, "description": p.description, "sku": p.sku, "price": str(p.price), "currency": p.currency, "images": [i.image_url for i in sorted(p.images, key=lambda z: z.sort_order)], "variants": [{"id": v.id, "size": v.size, "color": v.color, "stock": v.stock} for v in p.variants]}

@router.post("/admin/products")
async def create_product(payload: ProductCreate, admin=Depends(require_roles("SUPER_ADMIN", "ADMIN")), db: AsyncSession = Depends(get_db)):
    p = Product(name=payload.name, description=payload.description, sku=payload.sku, category_id=payload.category_id, price=payload.price, old_price=payload.old_price, currency=payload.currency.upper(), material=payload.material, is_published=payload.is_published)
    for image_url in payload.images:
        p.images.append(ProductImage(image_url=image_url, is_primary=(len(p.images) == 0), sort_order=len(p.images)))
    for item in payload.variants:
        p.variants.append(ProductVariant(size=item.size, color=item.color, sku=item.sku, stock=item.stock))
    db.add(p)
    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(409, "Could not create product. Check SKU and variant uniqueness.")
    return {"id": p.id, "name": p.name}

@router.patch("/admin/products/{product_id}/publish")
async def publish_product(product_id: int, published: bool, admin=Depends(require_roles("SUPER_ADMIN", "ADMIN")), db: AsyncSession = Depends(get_db)):
    p = await db.get(Product, product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    p.is_published = published
    await db.commit()
    return {"id": p.id, "is_published": p.is_published}

@router.post("/orders")
async def create_order(payload: dict, user_data=Depends(current_telegram_user), db: AsyncSession = Depends(get_db)):
    # Server recalculates prices and reserves stock atomically; client totals are never trusted.
    user = (await db.execute(select(User).where(User.telegram_id == int(user_data["id"])))) .scalar_one_or_none()
    if not user:
        user = User(telegram_id=int(user_data["id"]), first_name=user_data.get("first_name", ""), username=user_data.get("username"))
        db.add(user)
        await db.flush()
    items = payload.get("items", [])
    if not items or len(items) > 30:
        raise HTTPException(400, "Order must contain between 1 and 30 items")
    if not payload.get("phone") or not payload.get("country") or not payload.get("city"):
        raise HTTPException(400, "Phone, country and city are required")
    order_items, subtotal = [], Decimal("0.00")
    order_currency = None
    try:
        for item in items:
            quantity = int(item.get("quantity", 0))
            if quantity < 1 or quantity > 20:
                raise HTTPException(400, "Invalid quantity")
            variant = (await db.execute(select(ProductVariant).where(ProductVariant.id == int(item["variant_id"])).with_for_update())).scalar_one_or_none()
            if not variant or variant.stock < quantity:
                raise HTTPException(409, "Selected variant is unavailable")
            product = await db.get(Product, variant.product_id)
            if not product or not product.is_published or product.is_archived:
                raise HTTPException(409, "Product is unavailable")
            if order_currency is None:
                order_currency = product.currency
            elif order_currency != product.currency:
                raise HTTPException(400, "A single order cannot contain different currencies")
            variant.stock -= quantity
            line_total = product.price * quantity
            subtotal += line_total
            order_items.append(OrderItem(product_id=product.id, variant_id=variant.id, product_name=product.name, size=variant.size, color=variant.color, quantity=quantity, unit_price=product.price, line_total=line_total))
        delivery_method = str(payload.get("delivery_method", "PICKUP"))
        if delivery_method not in {"PICKUP", "DELIVERY"}:
            raise HTTPException(400, "Invalid delivery method")
        if delivery_method == "DELIVERY" and not payload.get("address"):
            raise HTTPException(400, "Delivery address is required")
        # Delivery fees are intentionally zero until server-side delivery zones and rates are configured.
        # Never accept a fee calculated by the browser as authoritative.
        delivery_fee = Decimal("0.00")
        order = Order(order_number="FS-" + secrets.token_hex(4).upper(), user_id=user.id, country=str(payload["country"])[:80], city=str(payload["city"])[:100], address=str(payload.get("address", ""))[:500], phone=str(payload["phone"])[:32], delivery_method=delivery_method, currency=order_currency or "TJS", subtotal=subtotal, delivery_fee=delivery_fee, total=subtotal + delivery_fee, comment=str(payload.get("comment", ""))[:1000], items=order_items)
        db.add(order)
        await db.commit()
        return {"order_number": order.order_number, "status": order.status, "payment_status": order.payment_status, "total": str(order.total), "currency": order.currency}
    except HTTPException:
        await db.rollback()
        raise
    except Exception:
        await db.rollback()
        raise HTTPException(400, "Could not create order")

@router.get("/my/orders")
async def my_orders(user_data=Depends(current_telegram_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.telegram_id == int(user_data["id"])))) .scalar_one_or_none()
    if not user:
        return []
    rows = (await db.execute(select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc()).limit(100))).scalars().all()
    return [{"order_number": x.order_number, "status": x.status, "payment_status": x.payment_status, "total": str(x.total), "currency": x.currency, "created_at": x.created_at.isoformat()} for x in rows]

@router.get("/admin/orders")
async def admin_orders(admin=Depends(current_admin), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Order).options(selectinload(Order.items)).order_by(Order.created_at.desc()).limit(200))).scalars().all()
    return [{"order_number": o.order_number, "status": o.status, "total": str(o.total), "currency": o.currency, "phone": o.phone, "city": o.city, "items": [{"name": i.product_name, "size": i.size, "color": i.color, "quantity": i.quantity} for i in o.items]} for o in rows]

@router.patch("/admin/orders/{order_number}/status")
async def update_order_status(order_number: str, payload: dict, admin=Depends(current_admin), db: AsyncSession = Depends(get_db)):
    allowed = {"NEW", "CONFIRMED", "PROCESSING", "READY_FOR_SHIPMENT", "SHIPPED", "DELIVERED", "CANCELLED"}
    status = str(payload.get("status", ""))
    if status not in allowed:
        raise HTTPException(400, "Invalid order status")
    order = (await db.execute(select(Order).where(Order.order_number == order_number).with_for_update())).scalar_one_or_none()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.status == "CANCELLED" or order.status == "DELIVERED":
        raise HTTPException(409, "Final order status cannot be changed")
    if status == "CANCELLED":
        for item in (await db.execute(select(OrderItem).where(OrderItem.order_id == order.id))).scalars().all():
            if item.variant_id:
                variant = await db.get(ProductVariant, item.variant_id, with_for_update=True)
                if variant:
                    variant.stock += item.quantity
    order.status = status
    await db.commit()
    return {"order_number": order.order_number, "status": order.status}
