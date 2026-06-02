import { useEffect, useState } from "react";
import { api, Order } from "../api";

const STATUS_RU: Record<string, string> = {
  new: "Ожидает оплаты",
  paid: "Оплачен",
  processing: "В работе",
  delivered: "Доставлен",
  cancelled: "Отменён",
};

export default function Account() {
  const [me, setMe] = useState<{ first_name: string; username: string; phone: string } | null>(null);
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.me().then(setMe).catch(() => {}), api.orders().then(setOrders).catch(() => {})])
      .finally(() => setLoading(false));
  }, []);

  return (
    <>
      <header className="header"><h1>Кабинет</h1></header>

      {me && (
        <div className="list">
          <div className="line">
            <div className="thumb" style={{ display: "flex", alignItems: "center", justifyContent: "center", fontSize: 24 }}>👤</div>
            <div className="grow">
              <div>{me.first_name || "Гость"}</div>
              <div className="muted">{me.username ? "@" + me.username : ""} {me.phone}</div>
            </div>
          </div>
        </div>
      )}

      <div className="header" style={{ paddingTop: 8 }}><h1 style={{ fontSize: 20 }}>Мои заказы</h1></div>
      <div className="list">
        {loading && <div className="muted">Загрузка…</div>}
        {!loading && orders.length === 0 && <div className="muted">Заказов пока нет</div>}
        {orders.map((o) => (
          <div className="order" key={o.id}>
            <div className="head">
              <strong>Заказ #{o.id}</strong>
              <span className={`badge ${o.status}`}>{STATUS_RU[o.status] || o.status}</span>
            </div>
            <div className="muted">{new Date(o.created_at).toLocaleString("ru-RU")}</div>
            <div style={{ margin: "6px 0" }}>
              {o.items.map((it, i) => (
                <div key={i} className="muted">{it.title} × {it.quantity}</div>
              ))}
            </div>
            <strong>{o.total.toLocaleString("ru-RU")} ₽</strong>
          </div>
        ))}
      </div>
    </>
  );
}
