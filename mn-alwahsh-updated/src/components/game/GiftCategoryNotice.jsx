// Shown on the home screen to a player who was gifted a free premium category:
// pick one, confirm, and it stays open on their account. Closing it keeps the
// gift; it is offered again the next time the game is opened.
import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion } from 'framer-motion';
import { fetchMyGift, claimGift } from '@/utils/categoryGifts';
import { fetchUnlockedCategories } from '@/utils/entitlements';
import { loadCategoriesFast } from '@/utils/categoryCache';
import { isPremiumCategory } from '@/utils/premiumConfig';
import { isHiddenCategory } from '@/utils/hiddenCategories';
import { displayName, getIcon } from '@/utils/categoryIcons';

let closedThisVisit = false; // don't nag every time the player returns to the home screen

const ERRORS = {
  'no-gift': 'تم استخدام هذه الهدية من قبل',
  'already-owned': 'هذه الفئة مفتوحة لديك بالفعل، اختر فئة أخرى',
};

const primary = { width: '100%', padding: '11px 0', borderRadius: 12, border: 'none', color: '#fff',
  background: 'linear-gradient(135deg, #8B0000, #CC0000)', fontFamily: 'inherit', fontWeight: 800, fontSize: 16, touchAction: 'manipulation' };
const secondary = { width: '100%', padding: '10px 0 0', border: 'none', background: 'none', color: '#FF9999',
  fontFamily: 'inherit', fontSize: 14, touchAction: 'manipulation' };

export default function GiftCategoryNotice() {
  const [gift, setGift] = useState(null);
  const [options, setOptions] = useState([]);
  const [picked, setPicked] = useState(null);
  const [step, setStep] = useState('pick'); // pick | confirm | done
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (closedThisVisit) return undefined;
    let cancelled = false;
    (async () => {
      const g = await fetchMyGift();
      if (!g || cancelled) return;
      const [cats, owned] = await Promise.all([loadCategoriesFast(), fetchUnlockedCategories()]);
      if (cancelled || owned.includes('__ALL__')) return;
      const list = cats.filter(c => isPremiumCategory(c) && !isHiddenCategory(c) && !owned.includes(c));
      if (!list.length) return;
      setOptions(list);
      setGift(g);
    })().catch(() => {});
    return () => { cancelled = true; };
  }, []);

  if (!gift) return null;

  const close = () => { closedThisVisit = true; setGift(null); };

  const confirm = async () => {
    setBusy(true);
    setError(null);
    try {
      const left = await claimGift(picked);
      setGift(g => ({ ...g, remaining: left }));
      setOptions(list => list.filter(c => c !== picked));
      setStep('done');
    } catch (e) {
      setError(ERRORS[e?.message] || 'تعذّر فتح الفئة، حاول مرة أخرى');
      setStep('pick');
    } finally {
      setBusy(false);
    }
  };

  const more = gift.remaining > 0 && options.length > 0;

  return createPortal(
    <div dir="rtl" style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.65)', zIndex: 9999,
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 16 }}>
      <motion.div role="dialog" aria-modal="true" aria-label="هدية فئة مجانية"
        initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ duration: 0.25 }}
        style={{ width: '100%', maxWidth: 400, maxHeight: '88dvh', display: 'flex', flexDirection: 'column',
          background: 'linear-gradient(160deg, #1a0000, #050000)', border: '1.5px solid #CC0000', borderRadius: 20,
          padding: '22px 18px 16px', color: '#FFE4E4', fontFamily: 'var(--font-cairo)', textAlign: 'center',
          boxShadow: '0 0 30px rgba(204,0,0,0.45)' }}>
        <div style={{ fontSize: 42, lineHeight: 1 }}>{step === 'done' ? '🔓' : '🎁'}</div>

        {step === 'pick' && (
          <>
            <div style={{ fontWeight: 800, fontSize: 20, margin: '10px 0 4px', color: '#FFD700' }}>
              {gift.player_name ? `هدية لك يا ${gift.player_name}!` : 'لديك هدية!'}
            </div>
            <div style={{ fontSize: 15, lineHeight: 1.7, marginBottom: 12 }}>
              لأنك لاعب مميز، اختر فئة واحدة نفتحها لك مجاناً وللأبد
            </div>
            {error && <div role="alert" style={{ color: '#FF7777', fontSize: 14, marginBottom: 8 }}>{error}</div>}
            <div style={{ overflowY: 'auto', minHeight: 0, display: 'grid', gridTemplateColumns: '1fr 1fr', gridAutoRows: 'max-content', gap: 8, marginBottom: 14 }}>
              {options.map(c => (
                <button key={c} aria-pressed={picked === c} onClick={() => setPicked(c)}
                  style={{ padding: '10px 6px', minHeight: 48, borderRadius: 12, color: '#FFE4E4', fontFamily: 'inherit',
                    fontWeight: 700, fontSize: 14, lineHeight: 1.4, touchAction: 'manipulation',
                    background: picked === c ? 'rgba(255,215,0,0.18)' : 'rgba(255,255,255,0.05)',
                    border: `1.5px solid ${picked === c ? '#FFD700' : 'rgba(204,0,0,0.5)'}` }}>
                  {getIcon(c)} {displayName(c)}
                </button>
              ))}
            </div>
            <button disabled={!picked} onClick={() => { setError(null); setStep('confirm'); }}
              style={{ ...primary, opacity: picked ? 1 : 0.45 }}>اختيار</button>
            <button onClick={close} style={secondary}>لاحقاً</button>
          </>
        )}

        {step === 'confirm' && (
          <>
            <div style={{ fontWeight: 800, fontSize: 20, margin: '10px 0 4px', color: '#FFD700' }}>{displayName(picked)}</div>
            <div style={{ fontSize: 15, lineHeight: 1.7, marginBottom: 16 }}>هل تريد فتح هذه الفئة؟ لا يمكن تغيير الاختيار بعد التأكيد</div>
            <button disabled={busy} onClick={confirm} style={{ ...primary, opacity: busy ? 0.5 : 1 }}>{busy ? 'جاري الفتح...' : 'نعم، افتحها'}</button>
            <button disabled={busy} onClick={() => setStep('pick')} style={secondary}>رجوع</button>
          </>
        )}

        {step === 'done' && (
          <>
            <div style={{ fontWeight: 800, fontSize: 20, margin: '10px 0 4px', color: '#FFD700' }}>ألف مبروك! 🎉</div>
            <div style={{ fontSize: 15, lineHeight: 1.7, marginBottom: 16 }}>فئة «{displayName(picked)}» صارت مفتوحة على حسابك</div>
            {more
              ? <button onClick={() => { setPicked(null); setStep('pick'); }} style={primary}>اختيار فئة أخرى</button>
              : <button onClick={close} style={primary}>يلا نلعب!</button>}
            {more && <button onClick={close} style={secondary}>لاحقاً</button>}
          </>
        )}
      </motion.div>
    </div>,
    document.body
  );
}
