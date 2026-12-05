import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './pages/App';
import './style.css';
(window as any).Telegram?.WebApp?.ready?.();
(window as any).Telegram?.WebApp?.expand?.();
createRoot(document.getElementById('root')!).render(<React.StrictMode><App /></React.StrictMode>);
