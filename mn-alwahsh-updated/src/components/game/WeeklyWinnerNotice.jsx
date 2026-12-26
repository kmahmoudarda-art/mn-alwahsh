import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion } from 'framer-motion';
import { getCurrentUser } from '@/utils/authClient';

// One-time congratulation shown only to the weekly challenge winner when they open the game.
// NOTE: the key must start with `mn_alwahsh_v3_` — supabaseClient.js wipes every other localStorage key on startup.
const WINNER_USER_ID = 'a65884f0-d11d-4ce2-bcea-21d8f3758724';
const SEEN_KEY = 'mn_alwahsh_v3_notice_weekly_winner_2026_12_26';

export default function WeeklyWinnerNotice() {
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (getCurrentUser()?.id !== WINNER_USER_ID) return;
    let seen = true;
    try { seen = !!localStorage.getItem(SEEN_KEY); } catch { seen = true; }
    if (seen) return;
    const t = setTimeout(() => {
      try { localStorage.setItem(SEEN_KEY, '1'); } catch {}
      setOpen(true);
    }, 1200);
    return () => clearTimeout(t);
  }, []);

  if (!open) return null;
  return createPortal(
    <div dir="rtl" style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.65)', zIndex: 10000,
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 16 }}>
      <motion.div initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 0.25 }}
        style={{ width: '100%', maxWidth: 380, background: 'linear-gradient(160deg, #1a0000, #050000)',
          border: '1.5px solid #CC0000', borderRadius: 20, padding: '24px 20px 18px', color: '#FFE4E4',
          fontFamily: 'var(--font-cairo)', textAlign: 'center', boxShadow: '0 0 30px rgba(204,0,0,0.45)' }}>
        <div style={{ fontSize: 46, lineHeight: 1 }}>🏆</div>
        <div style={{ fontWeight: 800, fontSize: 21, margin: '10px 0 6px', color: '#FFD700' }}>ألف مبروك يا فرح! 🎉</div>
        <div style={{ fontSize: 15, lineHeight: 1.8, marginBottom: 16 }}>
          أنتِ الفائزة بتحدي الأسبوع في من الوحش 👑<br />
          وهديتك فتح جميع الفئات مجاناً 🔓
        </div>
        <button onClick={() => setOpen(false)} style={{ width: '100%', padding: '11px 0', borderRadius: 12,
          background: 'linear-gradient(135deg, #8B0000, #CC0000)', color: '#fff', border: 'none',
          fontFamily: 'inherit', fontWeight: 800, fontSize: 16, touchAction: 'manipulation' }}>يلا نلعب!</button>
      </motion.div>
    </div>,
    document.body
  );
}
