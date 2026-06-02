import { useState } from "react";
import { api, Cart } from "../api";
import { tg, haptic } from "../telegram";

interface Props {
  cart: Cart;
  onCartChange: (c: Cart) => void;
  onToast: (m: string) => void;
  goCatalog: () => void;
}

export default function CartPage({ cart, onCartChange, onToast, goCatalog }: Props) {
  const [checkout, setCheckout] = useState(false);
  const [form, setForm] = useState({ recipient: "", phone: "", address: "", comment: "" });
  const [submitting, setSubmitting] = useState(false);

  const setQty = async (productId: number, qty: number) => {
    haptic();
    try {
      const c = qty <= 0 ? await api.removeFromCart(productId) : await api.addToCart(productId, qty);
      onCartChange(c);
    } catch (e: any) { onToast(e.message); }
  };

  const submit = async () => {
    if (!form.recipient || !form.phone || !form.address) {
      onToast("Заполните получателя, телефон и адрес");
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.checkout(form);
      const url = res.payment_url;
      // Открываем оплату ЮKassa. В реальном Mini App — tg.openLink / openInvoice.
      if (tg && url.startsWith("http")) tg.openLink(url);
      else window.location.href = url.startsWith("http") ? url : (import.meta as any).env?.VITE_API_BASE + url;
      onToast("Переходим к оплате…");
    } catch (e: any) {
      onToast(e.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (cart.items.length === 0) {
    return (
      <>
        <header className="header"><h1>Корзина</h1></header>
        <div className="empty">
          Пусто 🌿<br />
          <button className="btn" style={{ marginTop: 16 }} onClick={goCatalog}>В каталог</button>
        </div>
      </>
    );
  }

  return (
    <>
      <header className="header"><h1>Корзина</h1></header>

      <div className="list">
        {cart.items.map((it) => (
          <div className="line" key={it.product_id}>
            <div className="thumb" style={{ backgroundImage: `url(${it.image_url})` }} />
            <div className="grow">
              <div>{it.title}</div>
              <div className="muted">{it.price.toLocaleString("ru-RU")} ₽</div>
            </div>
            <div className="qty">
              <button className="qtybtn" onClick={() => setQty(it.product_id, it.quantity - 1)}>−</button>
              <span>{it.quantity}</span>
              <button className="qtybtn" onClick={() => setQty(it.product_id, it.quantity + 1)}>+</button>
            </div>
          </div>
        ))}
      </div>

      <div className="summary">
        <div className="total"><span>Итого</span><span>{cart.total.toLocaleString("ru-RU")} ₽</span></div>

        {!checkout ? (
          <button className="btn block" onClick={() => setCheckout(true)}>Оформить заказ</button>
        ) : (
          <>
            <input className="field" placeholder="Имя получателя" value={form.recipient}
              onChange={(e) => setForm({ ...form, recipient: e.target.value })} />
            <input className="field" placeholder="Телефон получателя" value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            <input className="field" placeholder="Адрес доставки" value={form.address}
              onChange={(e) => setForm({ ...form, address: e.target.value })} />
            <textarea className="field" placeholder="Текст открытки / пожелания" rows={2} value={form.comment}
              onChange={(e) => setForm({ ...form, comment: e.target.value })} />
            <button className="btn block" disabled={submitting} onClick={submit}>
              {submitting ? "Создаём заказ…" : "Перейти к оплате"}
            </button>
          </>
        )}
      </div>
    </>
  );
}
