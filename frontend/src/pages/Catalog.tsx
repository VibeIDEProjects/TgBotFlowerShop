import { useEffect, useState } from "react";
import { api, Cart, Product } from "../api";
import { haptic } from "../telegram";

interface Props {
  onCartChange: (c: Cart) => void;
  onToast: (m: string) => void;
}

export default function Catalog({ onCartChange, onToast }: Props) {
  const [categories, setCategories] = useState<string[]>([]);
  const [active, setActive] = useState<string | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { api.categories().then(setCategories).catch(() => {}); }, []);

  useEffect(() => {
    setLoading(true);
    api.products(active || undefined)
      .then(setProducts)
      .catch((e) => onToast(e.message))
      .finally(() => setLoading(false));
  }, [active]);

  const add = async (p: Product) => {
    haptic();
    try {
      const cart = await api.addToCart(p.id, 1);
      onCartChange(cart);
      onToast(`«${p.title}» в корзине`);
    } catch (e: any) { onToast(e.message); }
  };

  return (
    <>
      <header className="header">
        <h1>Цветы</h1>
        <span className="sub">доставка букетов</span>
      </header>

      <div className="chips">
        <button className={`chip ${!active ? "active" : ""}`} onClick={() => setActive(null)}>Все</button>
        {categories.map((c) => (
          <button key={c} className={`chip ${active === c ? "active" : ""}`} onClick={() => setActive(c)}>{c}</button>
        ))}
      </div>

      {loading ? (
        <div className="empty">Загружаем каталог…</div>
      ) : (
        <div className="grid">
          {products.map((p) => (
            <div className="card" key={p.id}>
              <div className="img" style={{ backgroundImage: `url(${p.image_url})` }} />
              <div className="body">
                <div className="title">{p.title}</div>
                <div className="price">{p.price.toLocaleString("ru-RU")} ₽</div>
                <div className="row">
                  {p.stock > 0 ? (
                    <button className="btn" onClick={() => add(p)}>В корзину</button>
                  ) : (
                    <span className="stock-out">Нет в наличии</span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </>
  );
}
