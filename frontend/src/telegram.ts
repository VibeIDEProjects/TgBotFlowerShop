// Тонкая обёртка над window.Telegram.WebApp.
// Даёт initData (для авторизации на бэкенде), тему, кнопки и хелперы.

interface TgWebApp {
  initData: string;
  initDataUnsafe: { user?: { id: number; first_name?: string; username?: string } };
  colorScheme: "light" | "dark";
  themeParams: Record<string, string>;
  ready: () => void;
  expand: () => void;
  openLink: (url: string) => void;
  MainButton: {
    setText: (t: string) => void;
    show: () => void;
    hide: () => void;
    onClick: (cb: () => void) => void;
    offClick: (cb: () => void) => void;
    showProgress: () => void;
    hideProgress: () => void;
  };
  HapticFeedback?: { impactOccurred: (s: string) => void };
}

declare global {
  interface Window {
    Telegram?: { WebApp: TgWebApp };
  }
}

export const tg: TgWebApp | undefined = window.Telegram?.WebApp;

// initData для заголовка Authorization. В dev (вне Telegram) подставляем фейк.
export function getInitData(): string {
  if (tg?.initData) return tg.initData;
  // dev-фоллбэк: бэкенд в dev-режиме (ALLOW_INSECURE_DEV) примет это.
  return "user=" + encodeURIComponent(JSON.stringify({ id: 555, first_name: "Dev", username: "dev" }));
}

export function initTelegram() {
  if (!tg) return;
  tg.ready();
  tg.expand();
  // Подхватываем тему Telegram в CSS-переменные.
  const p = tg.themeParams || {};
  const root = document.documentElement;
  const map: Record<string, string> = {
    "--tg-bg": p.bg_color || "#ffffff",
    "--tg-text": p.text_color || "#111111",
    "--tg-hint": p.hint_color || "#8a8a8e",
    "--tg-link": p.link_color || "#c25b7c",
    "--tg-button": p.button_color || "#c25b7c",
    "--tg-button-text": p.button_text_color || "#ffffff",
    "--tg-secondary-bg": p.secondary_bg_color || "#f4f1ef",
  };
  Object.entries(map).forEach(([k, v]) => root.style.setProperty(k, v));
}

export function haptic() {
  tg?.HapticFeedback?.impactOccurred("light");
}
