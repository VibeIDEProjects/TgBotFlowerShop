import { useEffect, useState, useCallback } from "react";
import { api, Cart } from "./api";
import Catalog from "./pages/Catalog";
import CartPage from "./pages/Cart";
import Account from "./pages/Account";

type Tab = "catalog" | "cart" | "account";

export default function App() {
  const [tab, setTab] = useState<Tab>("catalog");
  const [cart, setCart] = useState<Cart>({ items: [], total: 0 });
  const [toast, setToast] = useState<string | null>(null);

  const refreshCart = useCallback(async () => {
    try { setCart(await api.getCart()); } catch (e) { /* not authed yet */ }
  }, []);

  useEffect(() => { refreshCart(); }, [refreshCart]);

  const showToast = (msg: string) => {
    setToast(msg);
    setTimeout(() => setToast(null), 1800);
  };

  const cartCount = cart.items.reduce((s, i) => s + i.quantity, 0);

  return (
    <div className="app">
      {tab === "catalog" && <Catalog onCartChange={setCart} onToast={showToast} />}
      {tab === "cart" && <CartPage cart={cart} onCartChange={setCart} onToast={showToast} goCatalog={() => setTab("catalog")} />}
      {tab === "account" && <Account />}

      {toast && <div className="toast">{toast}</div>}

      <nav className="tabbar">
        <button className={`tab ${tab === "catalog" ? "active" : ""}`} onClick={() => setTab("catalog")}>
          <span className="ico">🌷</span>Каталог
        </button>
        <button className={`tab ${tab === "cart" ? "active" : ""}`} onClick={() => setTab("cart")}>
          <span className="ico">🛒{cartCount > 0 && <span className="cartbadge">{cartCount}</span>}</span>Корзина
        </button>
        <button className={`tab ${tab === "account" ? "active" : ""}`} onClick={() => setTab("account")}>
          <span className="ico">👤</span>Кабинет
        </button>
      </nav>
    </div>
  );
}
