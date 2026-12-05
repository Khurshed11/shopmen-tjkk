from app.models import Base, Product, ProductVariant, Order

def test_core_tables_exist():
    assert {"products", "product_variants", "orders", "order_items", "users"}.issubset(Base.metadata.tables)

def test_product_variant_unique_constraint():
    constraints = ProductVariant.__table__.constraints
    assert any(getattr(c, "name", None) == "uq_product_size_color" for c in constraints)
