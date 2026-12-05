import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion } from 'framer-motion';

// One-time announcement of new free categories. It is marked as seen the moment it is shown
// (not when it is dismissed), so a given device never sees it a second time.
// NOTE: must start with `mn_alwahsh_v3_` — supabaseClient.js wipes every other localStorage key on startup.
const SEEN_KEY = 'mn_alwahsh_v3_notice_new_cats';
const NEW_CATS = [
  ['🐍', 'برمجة بايثون'],
  ['🏰', 'التاريخ العربي والأندلس'],
  ['⚛️', 'فيزياء'],
  ['📐', 'الجبر'],
  ['🖥️', 'علوم الحاسوب (مع أسئلة بالصور)'],
];

export default function NewCategoriesNotice() {
  const [open, setOpen] = useState(false);

  useEffect(() => {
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
          border: '1.5px solid #CC0000', borderRadius: 20, padding: '22px 20px 18px', color: '#FFE4E4',
          fontFamily: 'var(--font-cairo)', textAlign: 'center', boxShadow: '0 0 30px rgba(204,0,0,0.45)' }}>
        <div style={{ fontSize: 38, lineHeight: 1 }}>🎉</div>
        <div style={{ fontWeight: 800, fontSize: 19, margin: '8px 0 4px', color: '#FFD700' }}>فئات جديدة ومجانية!</div>
        <div style={{ fontSize: 14, opacity: 0.9, marginBottom: 12 }}>أضفنا لكم هذه الفئات، جرّبوها الآن:</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 16 }}>
          {NEW_CATS.map(([icon, name]) => (
            <div key={name} style={{ background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.12)',
              borderRadius: 12, padding: '9px 12px', fontWeight: 700, fontSize: 15 }}>{icon} {name}</div>
          ))}
        </div>
        <button onClick={() => setOpen(false)} style={{ width: '100%', padding: '11px 0', borderRadius: 12,
          background: 'linear-gradient(135deg, #8B0000, #CC0000)', color: '#fff', border: 'none',
          fontFamily: 'inherit', fontWeight: 800, fontSize: 16, touchAction: 'manipulation' }}>يلا نلعب!</button>
      </motion.div>
    </div>,
    document.body
  );
}
