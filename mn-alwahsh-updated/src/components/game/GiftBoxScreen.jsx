import { motion } from 'framer-motion';
import { giftLabel } from '../../utils/multiplayerRules';

// Full-screen surprise box shown to the team that just answered a 🎁 tile
// correctly. They open it or skip it without knowing what is inside (same
// idea as the solo box); the result is shown before they continue.
// offer = { team, gift } while undecided, then { team, gift, opened }.
export default function GiftBoxScreen({ teamName, offer, onDecide, onDone }) {
  const decided = offer.opened !== undefined;
  const gift = offer.gift;
  const bad = gift.kind === 'points' && gift.value < 0;
  const color = bad ? '#E5333A' : '#46C98B';
  const icon = gift.kind === 'help' ? (gift.id === 'friend' ? '📞' : '🗑️') : bad ? '💸' : '⭐';

  const btn = {
    width: '100%', padding: '12px 16px', borderRadius: 12, fontFamily: 'var(--font-cairo)',
    fontWeight: 800, fontSize: 16, cursor: 'pointer',
  };

  return (
    <div dir="rtl" style={{
      position: 'fixed', inset: 0, zIndex: 1000001, display: 'flex', alignItems: 'center', justifyContent: 'center',
      background: 'radial-gradient(circle at 50% 40%, #2a0000 0%, #0a0000 100%)', padding: 20,
    }}>
      <div style={{ maxWidth: 360, width: '100%', textAlign: 'center', display: 'flex', flexDirection: 'column', gap: 14 }}>
        <motion.div
          key={decided ? (offer.opened ? 'res' : 'skip') : 'box'}
          initial={decided ? { scale: 0.2, rotate: -25, opacity: 0 } : false}
          animate={decided ? { scale: 1, rotate: 0, opacity: 1 } : { rotate: [-4, 4, -4] }}
          transition={decided ? { type: 'spring', stiffness: 220, damping: 14 } : { duration: 2, repeat: Infinity, ease: 'easeInOut' }}
          style={{ fontSize: 88, lineHeight: 1.2 }}>
          {!decided ? '🎁' : offer.opened ? icon : '🙈'}
        </motion.div>

        {!decided ? (
          <>
            <h2 style={{ margin: 0, fontFamily: 'var(--font-cairo)', fontWeight: 900, fontSize: 26, color: '#FFD700' }}>صندوق المفاجأة</h2>
            <p style={{ margin: 0, fontFamily: 'var(--font-cairo)', fontSize: 15, lineHeight: 1.9, color: 'rgba(255,255,255,0.9)' }}>
              {teamName}، أجبتم صح على خلية هدية! تفتحون الصندوق؟<br />
              قد تجدون نقاطاً أو وسيلة مساعدة إضافية، وقد يخونكم الحظ فتخسرون نقاطاً.<br />
              <b>لن ترون ما بداخله قبل أن تقرّروا، والقرار نهائي.</b>
            </p>
            <button style={{ ...btn, background: '#C4161C', border: '1px solid #FF3B3B', color: '#fff' }} onClick={() => onDecide(true)}>افتحوا الصندوق</button>
            <button style={{ ...btn, background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.2)', color: 'rgba(255,255,255,0.8)' }} onClick={() => onDecide(false)}>تخطّوا، لا نريد المخاطرة</button>
          </>
        ) : (
          <>
            <h2 style={{ margin: 0, fontFamily: 'var(--font-cairo)', fontWeight: 900, fontSize: 24, color: offer.opened ? color : 'rgba(255,255,255,0.85)' }}>
              {offer.opened ? giftLabel(gift) : 'تخطّيتم الصندوق'}
            </h2>
            {offer.opened && (
              <p style={{ margin: 0, fontFamily: 'var(--font-cairo)', fontSize: 14, color: 'rgba(255,255,255,0.7)' }}>
                {gift.kind === 'help' ? 'تُضاف لوسائل المساعدة عندكم' : bad ? 'حظ سيئ!' : 'مبروك!'}
              </p>
            )}
            <button style={{ ...btn, background: '#C4161C', border: '1px solid #FF3B3B', color: '#fff' }} onClick={onDone}>تابعوا</button>
          </>
        )}
      </div>
    </div>
  );
}
