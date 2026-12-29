import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion } from 'framer-motion';
import { getCurrentUser } from '@/utils/authClient';

// One-time messages, each shown only to one signed-in player when they open the game.
// Players are identified by account id: this file ships to every browser, so never put an email here.
// NOTE: seenKey must start with `mn_alwahsh_v3_` — supabaseClient.js wipes every other localStorage key on startup.
const NOTICES = [
  {
    userId: 'a65884f0-d11d-4ce2-bcea-21d8f3758724',
    seenKey: 'mn_alwahsh_v3_notice_weekly_winner_2026_12_26',
    icon: '🏆',
    title: 'ألف مبروك يا فرح! 🎉',
    lines: ['أنتِ الفائزة بتحدي الأسبوع في من الوحش 👑', 'وهديتك فتح جميع الفئات مجاناً 🔓'],
  },
  {
    userId: 'e4dbad6e-e282-443b-be15-ae967623b49d',
    seenKey: 'mn_alwahsh_v3_notice_new_cats_2026_12_30',
    icon: '💛',
    title: 'شكراً يا بتول! 🌟',
    lines: ['تم نشر الفئات التي طلبتِها:', 'إعراب ✍️ · أغاني أجنبية 🎸 · صورة عن قرب 🔍', 'شكراً لأنك لاعبة مميزة، ونتمنى لك يوماً جميلاً مع من الوحش 👹'],
  },
];

export default function WeeklyWinnerNotice() {
  const [notice, setNotice] = useState(null);

  useEffect(() => {
    const id = getCurrentUser()?.id;
    if (!id) return;
    let next = null;
    try { next = NOTICES.find(n => n.userId === id && !localStorage.getItem(n.seenKey)); } catch { next = null; }
    if (!next) return;
    const t = setTimeout(() => {
      try { localStorage.setItem(next.seenKey, '1'); } catch {}
      setNotice(next);
    }, 1200);
    return () => clearTimeout(t);
  }, []);

  if (!notice) return null;
  return createPortal(
    <div dir="rtl" style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.65)', zIndex: 10000,
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 16 }}>
      <motion.div initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 0.25 }}
        style={{ width: '100%', maxWidth: 380, background: 'linear-gradient(160deg, #1a0000, #050000)',
          border: '1.5px solid #CC0000', borderRadius: 20, padding: '24px 20px 18px', color: '#FFE4E4',
          fontFamily: 'var(--font-cairo)', textAlign: 'center', boxShadow: '0 0 30px rgba(204,0,0,0.45)' }}>
        <div style={{ fontSize: 46, lineHeight: 1 }}>{notice.icon}</div>
        <div style={{ fontWeight: 800, fontSize: 21, margin: '10px 0 6px', color: '#FFD700' }}>{notice.title}</div>
        <div style={{ fontSize: 15, lineHeight: 1.8, marginBottom: 16 }}>
          {notice.lines.map(l => <div key={l}>{l}</div>)}
        </div>
        <button onClick={() => setNotice(null)} style={{ width: '100%', padding: '11px 0', borderRadius: 12,
          background: 'linear-gradient(135deg, #8B0000, #CC0000)', color: '#fff', border: 'none',
          fontFamily: 'inherit', fontWeight: 800, fontSize: 16, touchAction: 'manipulation' }}>يلا نلعب!</button>
      </motion.div>
    </div>,
    document.body
  );
}
