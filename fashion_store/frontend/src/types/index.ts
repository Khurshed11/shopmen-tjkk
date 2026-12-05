export type Variant = { id: number; size: string; color: string; stock: number };
export type Product = { id: number; name: string; description: string; sku: string; price: string; old_price?: string | null; currency: string; material?: string | null; images: string[]; variants: Variant[] };
