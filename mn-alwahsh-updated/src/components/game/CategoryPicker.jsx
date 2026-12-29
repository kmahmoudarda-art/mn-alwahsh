import { displayName } from '../../utils/categoryIcons';
import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Check, Lock } from 'lucide-react';
import { loadCategoriesFast, refresh as refreshCategories } from '../../utils/categoryCache';
import CATEGORY_ICONS, { getIcon } from '../../utils/categoryIcons';
import { isPremiumCategory, getPremiumPriceLabel, isTestAccount, ALL_CATEGORIES_PRICE, TRIAL_PRICE_ANDROID } from '../../utils/premiumConfig';
import { isSignedIn, getCurrentUser } from '../../utils/authClient';
import { fetchUnlockedCategories } from '../../utils/entitlements';
import { getSkuForCategory, ALL_CATEGORIES_SKU, TRIAL_SKU } from '../../utils/playProducts';
import { getAppStoreCategoryName } from '../../utils/appStoreCategoryNames';
import { isPlayBillingAvailable, buyAndGrant } from '../../utils/playBillingClient';
import { isStoreKitBillingAvailable, buyAndGrantWithStoreKit, restoreStoreKitPurchases, getStoreKitProductDetails } from '../../utils/storeKitBillingClient';
import { isRunningInAndroidApp, isRunningInIOSApp, isLikelyIOSDevice } from '../../utils/platform';
import { getValidSession } from '../../utils/authClient';
import { isHiddenCategory } from '../../utils/hiddenCategories';
import AuthForm from './AuthForm';

const CATEGORY_GROUPS = {
  '⚽ رياضة وكرة القدم': ['الأولمبياد', 'رياضة', 'محترف كرة', 'كلاسيكو', 'Champions League', 'كأس العالم', 'كأس العرب', 'كأس آسيا', 'المنتخب الأردني', 'ريال مدريد', 'Real Madrid', 'برشلونة', 'برشلونه', 'Barcelona', 'CR7', 'ميسي', 'football logo', 'جوائز رياضية'],
  '🎬 أفلام ومسرح': ['أفلام عربية', 'أفلام إنجليزية', 'أفلام رعب', 'أفلام احمد حلمي', 'مسرحيات عربية', 'مارفل وأفنجرز'],
  '📺 مسلسلات': ['باب الحارة', 'مسلسلات تركية', 'نتفليكس', 'جيم اوف ثرونز', 'Game of Thrones', 'Who Said GOT', 'مسلسلات رمضانية', 'بريكينج باد', 'بيكي بلايندرز', 'بريزون بريك', 'Friends'],
  '🎤 برامج تلفزيونية': ['Arab Idol', 'Arab Got Talent', 'Dubai Bling', 'جميل وهناء', 'جميل و هناء'],
  '🎵 موسيقى وفنانون': ['أغاني أجنبية', 'خمن الأغنية', 'خمن الصوت', 'أغاني', 'أغاني قديمة', 'لمن الاغنية', 'من غنى ؟', 'أم كلثوم', 'عبد الحليم', 'عمرو دياب', 'تامر حسني', 'حمو بيكا', 'فنانون عرب'],
  '🌍 جغرافيا وسفر': ['أعلام العالم', 'دول', 'عواصم ودول', 'عملات العالم', 'جغرافيا', 'سياحة و سفر', 'عجائب الدنيا', 'الألغاز الجغرافية'],
  '🕌 دول عربية': ['الإمارات', 'دبي', 'الأردن', 'السعودية', 'الكويت', 'عُمان', 'فلسطين', 'سوريا', 'لبنان'],
  '📖 لغة وأدب': ['إعراب', 'من قالها؟', 'لغات العالم وتحياتها', 'لهجات عربية', 'لغة عربية', 'شعر عربي', 'أمثال شعبية'],
  '🔬 علوم واختراعات': ['كيمياء حولنا', 'ماذا يحدث لو؟', 'طب وصحة', 'علوم', 'الفضاء والكواكب', 'جسم الإنسان', 'اختراعات ومخترعون', 'فيزياء'],
  '📚 ثقافة ومعلومات': ['أيها حدث أولاً؟', 'النباتات', 'اللياقة والرياضة الصحية', 'الأساطير والخرافات', 'جرائم وقضايا غامضة', 'كوارث غيّرت العالم', 'ملوك وملكات', 'أيام زمان', 'إتيكيت وعادات الشعوب', 'صح أم خرافة', 'معلومات عامة', 'أرقام قياسية', 'حقائق مجنونة', 'عادات غريبة', 'تاريخ', 'فلسفة', 'محاسبة', 'الحضارات القديمة', 'اقتصاد ومال', 'علم السلوك البشري', 'التاريخ العربي والأندلس'],
  '🧠 ألغاز وتحديات': ['صورة عن قرب', 'IQ', 'رياضيات', 'الغاز محيرة', 'فوازير', 'براندات', 'Logos', 'الجبر'],
  '🔤 إنجليزي': ['Grammar', 'Vocabulary', 'English Lang', 'English Questions', 'أسئلة إنجليزية'],
  '💻 تكنولوجيا وألعاب': ['تكنولوجيا', 'علوم الحاسوب', 'برمجة بايثون', 'هواتف ذكية', 'سيارات', 'WildRift', 'وايلد ريفت', 'League of Legends', 'Minecraft'],
  '👑 بنات وموضة': ['بنات فقط', 'سيفورا', 'Sephora', 'Guess Fashion', 'guess fashion easy', 'Guess Fashion Easy', 'Guess fashion easy', 'GUESS FASHION EASY'],
  '🧒 أطفال': ['kids', 'Kids', 'KIDS', 'kids guess', 'Kids Guess', 'Kids guess', 'KIDS GUESS', 'Kids guess ', 'Kids Guess ', 'kids easy', 'Kids Easy', 'Kids easy', 'KIDS EASY', 'أطفال', 'عالم الأطفال', 'سبيستون', 'رسوم متحركة', 'كرتون', 'من الشخصية ؟'],
  '☪️ ديني': ['الأركان والحج والعمرة', 'قصص الأنبياء', 'إسلامي', 'سيرة نبوية', 'فتوحات إسلامية', 'رمضان'],
  '🐾 حيوانات': ['حيوانات', 'حيوانات خطيرة', 'حيوانات خطرة', 'Dangerous Animals', 'كائنات البحر', 'حشرات'],
  '🍽️ أكل': ['حلويات العالم', 'قهوة وشاي', 'أكل عربي', 'أكلات العالم'],
};

const CAT_TO_GROUP = {};
for (const [group, cats] of Object.entries(CATEGORY_GROUPS)) {
  for (const cat of cats) {
    CAT_TO_GROUP[cat.toLowerCase().trim()] = group;
  }
}


function groupCategories(categories) {
  const groups = {};
  for (const g of Object.keys(CATEGORY_GROUPS)) groups[g] = [];
  for (const cat of categories) {
    if (isHiddenCategory(cat)) continue; // hidden entirely — not shown, not selectable
    const normalizedCat = typeof cat === 'string' ? cat.toLowerCase().trim() : '';
    const g = CAT_TO_GROUP[normalizedCat];
    if (g) {
      groups[g].push(cat);
    } else {
      if (!groups['🎲 متفرقات']) groups['🎲 متفرقات'] = [];
      groups['🎲 متفرقات'].push(cat);
    }
  }
  return Object.fromEntries(Object.entries(groups).filter(([, cats]) => cats.length > 0));
}

export default function CategoryPicker({ selected, onToggle, onSetSelected, max }) {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [openGroups, setOpenGroups] = useState(new Set());
  const [unlockPromptFor, setUnlockPromptFor] = useState(null);
  const [unlockedCategories, setUnlockedCategories] = useState([]);
  const [unlocking, setUnlocking] = useState(false);
  const [unlockError, setUnlockError] = useState(null);
  const [restoreMessage, setRestoreMessage] = useState(null);
  // One-game-only unlocks from the trial SKU — never written to Supabase,
  // never persisted, so it naturally resets whenever CategoryPicker remounts
  // for a new game. See TRIAL_PRICE_ANDROID note in premiumConfig.js.
  const [trialCategories, setTrialCategories] = useState([]);
  // iOS only: Apple's own localized prices ({ sku: "AED 14.99" }) for the
  // open unlock prompt. The AED reference prices in premiumConfig.js don't
  // match what the App Store charges (prices were rounded to Apple's price
  // points, and each storefront uses its own currency), so on iOS only
  // StoreKit's displayPrice is ever shown (App Review Guidelines 2.3/3.1).
  const [storePrices, setStorePrices] = useState({});

  // ── Request-a-category flow ──
  // A free suggestion — no payment involved (see send-category-request.js).
  // This just emails the request to the admin and logs it in Supabase so
  // nothing gets lost.
  const [showRequestModal, setShowRequestModal] = useState(false);
  const [requestCategoryName, setRequestCategoryName] = useState('');
  const [requestDetails, setRequestDetails] = useState('');
  const [requestSending, setRequestSending] = useState(false);
  const [requestSent, setRequestSent] = useState(false);
  const [requestError, setRequestError] = useState(null);

  async function handleSendCategoryRequest() {
    if (!requestCategoryName.trim()) {
      setRequestError('الرجاء كتابة اسم الفئة');
      return;
    }
    setRequestSending(true);
    setRequestError(null);
    try {
      const session = await getValidSession();
      if (!session?.access_token || !session?.user?.id) {
        setRequestError('الرجاء تسجيل الدخول أولاً');
        setRequestSending(false);
        return;
      }
      const res = await fetch('/.netlify/functions/send-category-request', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          userId: session.user.id,
          accessToken: session.access_token,
          userEmail: session.user.email,
          categoryName: requestCategoryName,
          details: requestDetails,
        }),
      });
      if (!res.ok) throw new Error('send-failed');
      setRequestSent(true);
    } catch {
      setRequestError('تعذّر إرسال الطلب، حاول لاحقاً');
    } finally {
      setRequestSending(false);
    }
  }

  function closeRequestModal() {
    setShowRequestModal(false);
    setRequestCategoryName('');
    setRequestDetails('');
    setRequestSent(false);
    setRequestError(null);
  }

  const loadEntitlements = () => {
    fetchUnlockedCategories().then(setUnlockedCategories);
  };

  const load = () => {
    setLoading(true);
    setError(null);
    // Instant list from the device cache / shipped snapshot, then the live list
    // replaces it as soon as it arrives (so new categories still show up).
    loadCategoriesFast()
      .then(setCategories)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
    refreshCategories().then((cats) => { if (cats?.length) setCategories(cats); }).catch(() => {});
    loadEntitlements();
  };

  useEffect(() => { load(); }, []);

  const showStorePrices = isRunningInIOSApp() && isStoreKitBillingAvailable();

  useEffect(() => {
    if (!unlockPromptFor || !showStorePrices) return;
    const skus = [getSkuForCategory(unlockPromptFor), ALL_CATEGORIES_SKU, TRIAL_SKU].filter(Boolean);
    let cancelled = false;
    getStoreKitProductDetails(skus).then((details) => {
      if (cancelled) return;
      const prices = {};
      for (const d of details || []) prices[d.itemId] = d.price;
      setStorePrices((prev) => ({ ...prev, ...prices }));
    });
    return () => { cancelled = true; };
  }, [unlockPromptFor, showStorePrices]);

  // " — <price>" suffix for the unlock prompt: Apple's price on iOS (empty
  // until StoreKit answers, never a guessed one), the AED reference price
  // everywhere else.
  const priceSuffix = (sku, fallbackLabel) => {
    if (!showStorePrices) return ` — ${fallbackLabel}`;
    return storePrices[sku] ? ` — ${storePrices[sku]}` : '';
  };

  // '__ALL__' is the sentinel granted for the whole-bundle purchase — its
  // presence means every current AND future premium category is unlocked,
  // not just whatever existed at purchase time (see verify-play-purchase.js).
  const isUnlocked = (name) => !isPremiumCategory(name) || unlockedCategories.includes('__ALL__') || unlockedCategories.includes(name) || trialCategories.includes(name) || isTestAccount(getCurrentUser());

  const toggleGroup = (g) => {
    setOpenGroups(prev => {
      const next = new Set(prev);
      next.has(g) ? next.delete(g) : next.add(g);
      return next;
    });
  };

  const pickRandom = () => {
    if (!categories.length) return;
    const eligible = categories.filter(c => !isHiddenCategory(c) && isUnlocked(c));
    const pool = eligible.length ? eligible : categories.filter(c => !isHiddenCategory(c));
    const shuffled = [...pool].sort(() => Math.random() - 0.5);
    onSetSelected(shuffled.slice(0, Math.min(max, shuffled.length)));
  };

  // Short technical reason shown in small print after the generic error,
  // so a failed purchase can be diagnosed from a screenshot: the native
  // bridge's code ("product-not-found", StoreKit's own message, ...) or
  // the verify function's JSON error/detail. null = the player cancelled.
  const purchaseErrorReason = (err) => {
    const msg = String(err?.message || err || 'unknown');
    if (msg === 'canceled' || msg === 'USER_CANCELED') return null;
    try {
      const data = JSON.parse(msg);
      return String(data.detail || data.error || msg).slice(0, 120);
    } catch {
      return msg.slice(0, 120);
    }
  };

  // Shared setup for all three Play Billing purchase paths below: needs a
  // signed-in Supabase session (its access token is what lets
  // verify-play-purchase.js insert into `purchases` under the existing RLS
  // policy — see entitlements.js).
  const withSession = async (fn) => {
    setUnlockError(null);
    setUnlocking(true);
    try {
      const session = await getValidSession();
      if (!session?.access_token || !session?.user?.id) {
        setUnlockError('يجب تسجيل الدخول أولاً');
        return;
      }
      await fn(session);
    } catch (err) {
      console.error('[CategoryPicker] purchase failed:', err);
      const reason = purchaseErrorReason(err);
      if (reason === null) return; // the player cancelled the store sheet — not an error
      setUnlockError(`تعذر إتمام عملية الشراء — حاول مرة أخرى (${reason})`);
    } finally {
      setUnlocking(false);
    }
  };

  // Picks whichever native purchase bridge the app is actually running
  // inside — Google Play Billing on Android, StoreKit on iOS. Neither
  // path is reachable from the open web (see nativeBillingReady below),
  // so this never runs in a plain browser tab.
  const buyNative = (args) => (
    isRunningInAndroidApp() ? buyAndGrant(args) : buyAndGrantWithStoreKit(args)
  );

  const handleUnlock = (name) => withSession(async (session) => {
    const sku = getSkuForCategory(name);
    if (!sku) { setUnlockError('هذه الفئة غير متاحة للشراء حالياً'); return; }
    await buyNative({ sku, userId: session.user.id, accessToken: session.access_token });
    loadEntitlements();
    setUnlockPromptFor(null);
  });

  const handleUnlockAll = () => withSession(async (session) => {
    await buyNative({ sku: ALL_CATEGORIES_SKU, userId: session.user.id, accessToken: session.access_token });
    loadEntitlements();
    setUnlockPromptFor(null);
  });

  // One-game-only unlock — grants nothing in Supabase, just adds the
  // category to local trialCategories state for the rest of this session.
  const handleTrial = (name) => withSession(async (session) => {
    await buyNative({
      sku: TRIAL_SKU,
      userId: session.user.id,
      accessToken: session.access_token,
      trialCategory: name,
    });
    setTrialCategories(prev => prev.includes(name) ? prev : [...prev, name]);
    setUnlockPromptFor(null);
  });

  // Deliberately doesn't go through withSession — that helper's catch block
  // always shows the generic "purchase failed" wording, and that text was
  // never even rendered here (it only renders inside the unlock-prompt
  // modal). The result was this button doing something invisible: tap it
  // and, success or failure, nothing on screen ever changed — see S-07.
  const handleRestore = async () => {
    setRestoreMessage(null);
    setUnlocking(true);
    try {
      const session = await getValidSession();
      if (!session?.access_token || !session?.user?.id) {
        setRestoreMessage('يجب تسجيل الدخول أولاً');
        return;
      }
      const { ok, restored } = await restoreStoreKitPurchases({ userId: session.user.id, accessToken: session.access_token });
      if (!ok) {
        setRestoreMessage('تعذّرت استعادة المشتريات — حاول مرة أخرى');
        return;
      }
      await loadEntitlements();
      setRestoreMessage(restored.length
        ? `تمت استعادة ${restored.length} من مشترياتك`
        : 'لا توجد مشتريات سابقة على هذا الحساب');
    } catch (err) {
      console.error('[CategoryPicker] restore failed:', err);
      setRestoreMessage('تعذّرت استعادة المشتريات — حاول مرة أخرى');
    } finally {
      setUnlocking(false);
    }
  };

  if (loading) return <p className="text-center font-tajawal text-sm py-4" style={{ color: '#FF6666' }}>جاري تحميل الفئات...</p>;

  if (error) return (
    <div className="text-center py-4 space-y-2">
      <p className="font-tajawal text-xs break-all" style={{ color: '#FF6666' }}>{error}</p>
      <button onClick={load} className="text-xs underline font-cairo" style={{ color: '#CC0000' }}>إعادة المحاولة</button>
    </div>
  );

  const grouped = groupCategories(categories);
  const hasLockedCategories = categories.some((c) => isPremiumCategory(c) && !isUnlocked(c));

  return (
    <>
      <style>{`
        .category-scroll::-webkit-scrollbar { width: 6px; }
        .category-scroll::-webkit-scrollbar-track { background: transparent; }
        .category-scroll::-webkit-scrollbar-thumb { background: rgba(139,0,0,0.5); border-radius: 10px; }
        .cat-btn:hover {
          box-shadow: 0 0 12px rgba(204,0,0,0.6), inset 0 0 8px rgba(139,0,0,0.2) !important;
          border-color: #CC0000 !important;
        }
        @media (orientation: landscape) and (max-height: 600px) {
          .cat-scroll-area { height: calc(100svh - 130px) !important; }
          .cat-btn { height: 64px !important; }
          .cat-btn span:first-child { font-size: 22px !important; }
          .cat-btn span:last-child { font-size: 10px !important; }
        }
      `}</style>

      {/* Random pick button */}
      <motion.button
        whileTap={{ scale: 0.92 }}
        onClick={pickRandom}
        dir="rtl"
        className="w-full mb-3 flex items-center justify-center gap-2 rounded-xl font-cairo font-bold"
        style={{
          padding: '10px 16px',
          background: 'linear-gradient(135deg, rgba(80,0,0,0.7), rgba(40,0,0,0.9))',
          border: '1.5px solid #CC0000',
          color: '#FFE4E4',
          fontSize: 14,
          boxShadow: '0 0 12px rgba(139,0,0,0.4)',
          cursor: 'pointer',
        }}
      >
        <span style={{ fontSize: 18 }}>🎲</span>
        اختيار عشوائي
      </motion.button>

      {/* Request a new category */}
      <motion.button
        whileTap={{ scale: 0.92 }}
        onClick={() => setShowRequestModal(true)}
        dir="rtl"
        className="w-full mb-3 flex items-center justify-center gap-2 rounded-xl font-cairo font-bold"
        style={{
          padding: '10px 16px',
          background: 'linear-gradient(135deg, rgba(255,215,0,0.14), rgba(255,165,0,0.08))',
          border: '1.5px solid rgba(255,215,0,0.5)',
          color: '#FFD700',
          fontSize: 14,
          cursor: 'pointer',
        }}
      >
        <span style={{ fontSize: 18 }}>🎯</span>
        اطلب فئة جديدة
      </motion.button>

      {hasLockedCategories && !isSignedIn() && (
        <p dir="rtl" className="font-tajawal text-center" style={{
          fontSize: 12, color: '#FFD700', marginBottom: 10,
          background: 'rgba(255,215,0,0.08)', border: '1px solid rgba(255,215,0,0.3)',
          borderRadius: 10, padding: '8px 10px',
        }}>
          {(isRunningInAndroidApp() || isRunningInIOSApp())
            ? '🔒 سجّل الدخول لفتح المزيد من الفئات'
            : '🔒 سجّل الدخول لفتح المزيد من الفئات أو شرائها'}
        </p>
      )}

      {/* Apple (Guideline 3.1.2 / 3.1.1) requires a distinct, reachable
          "Restore" button. Real entitlements already live in Supabase keyed
          by account (see entitlements.js), so this mainly re-syncs a device
          that somehow missed a grant — never the only way to get back paid
          categories. Must stay visible even when signed out (App Review
          tests without a real account) — handleRestore() already prompts
          for sign-in itself if needed, so the button can't be gated behind
          isSignedIn() here or Review never sees it at all. */}
      {isRunningInIOSApp() && (
        <div className="mb-3 text-center">
          <button
            onClick={handleRestore}
            disabled={unlocking}
            dir="rtl"
            className="w-full font-tajawal text-xs disabled:opacity-50"
            style={{ color: '#FF9999', textDecoration: 'underline', background: 'none', border: 'none', cursor: 'pointer' }}
          >
            {unlocking ? '...' : 'استعادة المشتريات السابقة'}
          </button>
          {restoreMessage && (
            <p dir="rtl" className="font-tajawal text-xs" style={{ color: '#FFD700', marginTop: 4 }}>{restoreMessage}</p>
          )}
        </div>
      )}

      <div className="cat-scroll-area category-scroll overflow-y-auto overflow-x-hidden" style={{ height: '60vh', scrollBehavior: 'smooth' }}>
        {Object.entries(grouped).map(([groupName, cats]) => {
          const isOpen = openGroups.has(groupName);
          const selectedCount = cats.filter(c => selected.includes(c)).length;

          return (
            <div key={groupName} style={{ marginBottom: 6 }}>
              {/* Collapsible group header */}
              <button
                onClick={() => toggleGroup(groupName)}
                dir="rtl"
                style={{
                  width: '100%', display: 'flex', alignItems: 'center',
                  justifyContent: 'space-between',
                  fontSize: 13, fontWeight: 700, color: '#CC0000',
                  textShadow: '0 0 8px rgba(204,0,0,0.5)',
                  padding: '10px 10px',
                  borderRadius: isOpen ? '10px 10px 0 0' : 10,
                  background: isOpen ? 'rgba(80,0,0,0.4)' : 'rgba(40,0,0,0.5)',
                  border: '1px solid rgba(139,0,0,0.35)',
                  cursor: 'pointer', fontFamily: 'var(--font-cairo)',
                  transition: 'background 0.2s',
                  marginBottom: 0,
                }}
              >
                <span style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                  {groupName}
                  {selectedCount > 0 && (
                    <span style={{
                      background: '#CC0000', color: '#fff', borderRadius: 99,
                      fontSize: 10, fontWeight: 800, padding: '1px 7px',
                      boxShadow: '0 0 6px rgba(204,0,0,0.6)',
                    }}>
                      {selectedCount}
                    </span>
                  )}
                </span>
                <span style={{
                  fontSize: 11, opacity: 0.7, display: 'inline-block',
                  transition: 'transform 0.2s',
                  transform: isOpen ? 'rotate(180deg)' : 'rotate(0deg)',
                }}>▼</span>
              </button>

              <AnimatePresence initial={false}>
                {isOpen && (
                  <motion.div
                    key="content"
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    transition={{ duration: 0.22, ease: 'easeInOut' }}
                    style={{
                      overflow: 'hidden',
                      background: 'rgba(20,0,0,0.3)',
                      borderRadius: '0 0 10px 10px',
                      border: '1px solid rgba(139,0,0,0.2)',
                      borderTop: 'none',
                      marginBottom: 4,
                    }}
                  >
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 8, padding: 8 }}>
                      {cats.map((name) => {
                        const isSelected = selected.includes(name);
                        const isDisabled = !isSelected && selected.length >= max;
                        const emoji = getIcon(name);
                        const locked = isPremiumCategory(name) && !isUnlocked(name);

                        return (
                          <motion.button
                            key={name}
                            whileHover={!isDisabled ? { scale: 1.05 } : {}}
                            whileTap={!isDisabled ? { scale: 0.95 } : {}}
                            onClick={() => {
                              if (isDisabled) return;
                              if (locked) { setUnlockPromptFor(name); return; }
                              onToggle(name);
                            }}
                            disabled={isDisabled}
                            dir="rtl"
                            className="cat-btn relative rounded-xl border-2 transition-all duration-200 flex flex-col items-center justify-center gap-1"
                            style={{
                              height: 85,
                              background: isSelected
                                ? 'linear-gradient(135deg, rgba(139,0,0,0.5), rgba(74,0,0,0.7))'
                                : isDisabled ? 'rgba(26,0,0,0.3)' : 'rgba(26,0,0,0.6)',
                              border: isSelected
                                ? '2px solid #CC0000'
                                : isDisabled ? '2px solid #2a0000' : '2px solid #4a0000',
                              boxShadow: isSelected ? '0 0 15px rgba(204,0,0,0.5), inset 0 0 8px rgba(139,0,0,0.3)' : 'none',
                              opacity: isDisabled ? 0.4 : locked ? 0.75 : 1,
                            }}
                          >
                            <span style={{ fontSize: 32, lineHeight: 1 }}>{emoji}</span>
                            <span
                              className="font-tajawal text-center leading-tight px-1"
                              style={{ fontSize: 12, color: '#FFE4E4', fontWeight: 600 }}
                            >
                              {displayName(name)}
                            </span>
                            {isSelected && (
                              <div
                                className="absolute top-1 right-1 w-4 h-4 rounded-full flex items-center justify-center shadow"
                                style={{ background: '#CC0000' }}
                              >
                                <Check className="w-2.5 h-2.5" style={{ color: '#FFE4E4' }} />
                              </div>
                            )}
                            {locked && (
                              <div
                                className="absolute top-1 right-1 w-5 h-5 rounded-full flex items-center justify-center shadow"
                                style={{ background: 'rgba(0,0,0,0.75)', border: '1px solid #FFD700' }}
                                title="فئة مميزة — بحاجة لفتحها"
                              >
                                <Lock className="w-3 h-3" style={{ color: '#FFD700' }} />
                              </div>
                            )}
                            {locked && getAppStoreCategoryName(getSkuForCategory(name)) && (
                              // Small secondary label matching this category's
                              // registered App Store Connect / Play Console
                              // product name (see appStoreCategoryNames.js) —
                              // purely so the purchasable-product name a store
                              // reviewer looks for is visible somewhere on the
                              // tile that sells it. Deliberately subtle: real
                              // players use the name above (`name`), not this.
                              <span
                                className="font-tajawal text-center leading-tight px-1"
                                style={{ fontSize: 8, color: 'rgba(255,228,228,0.45)' }}
                              >
                                {getAppStoreCategoryName(getSkuForCategory(name))}
                              </span>
                            )}
                          </motion.button>
                        );
                      })}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>

      {/* Unlock prompt — real purchases go through Google Play Billing only,
          see playBillingClient.js / verify-play-purchase.js. Web visitors
          get pointed to the Play Store instead of a buy button. */}
      <AnimatePresence>
        {unlockPromptFor && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setUnlockPromptFor(null)}
            style={{
              position: 'fixed', inset: 0, zIndex: 200,
              background: 'rgba(0,0,0,0.7)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              padding: 20,
            }}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              onClick={(e) => e.stopPropagation()}
              dir="rtl"
              style={{
                width: '100%', maxWidth: 340,
                background: 'linear-gradient(135deg, #2a0000, #140000)',
                border: '1.5px solid #FFD700',
                borderRadius: 16,
                padding: 24,
                textAlign: 'center',
                boxShadow: '0 0 30px rgba(255,215,0,0.25)',
              }}
            >
              <Lock className="w-8 h-8 mx-auto mb-3" style={{ color: '#FFD700' }} />
              <h3 className="font-cairo font-bold text-lg mb-1" style={{ color: '#FFE4E4' }}>
                {unlockPromptFor}
              </h3>
              <p className="font-tajawal text-sm mb-1" style={{ color: '#FF9999' }}>
                فئة مميزة{priceSuffix(getSkuForCategory(unlockPromptFor), getPremiumPriceLabel(unlockPromptFor))}
              </p>
              {getAppStoreCategoryName(getSkuForCategory(unlockPromptFor)) && (
                // Registered product name for this purchase (see
                // appStoreCategoryNames.js) — shown on the actual purchase
                // screen so it's discoverable during store review, same as
                // on the tile above.
                <p className="font-tajawal text-xs mb-3" style={{ color: 'rgba(255,153,153,0.55)' }}>
                  {getAppStoreCategoryName(getSkuForCategory(unlockPromptFor))}
                </p>
              )}

              {isSignedIn() ? (
                <>
                  {unlockError && (
                    <p className="font-tajawal text-xs mb-2" style={{ color: '#FF6666' }}>{unlockError}</p>
                  )}
                  {(isRunningInAndroidApp() && isPlayBillingAvailable()) || (isRunningInIOSApp() && isStoreKitBillingAvailable()) ? (
                    <>
                      <button
                        onClick={() => handleUnlock(unlockPromptFor)}
                        disabled={unlocking}
                        className="w-full font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                        style={{ background: '#FFD700', color: '#2a0000' }}
                      >
                        {unlocking ? '...' : `فتح هذه الفئة${priceSuffix(getSkuForCategory(unlockPromptFor), getPremiumPriceLabel(unlockPromptFor))}`}
                      </button>
                      <button
                        onClick={handleUnlockAll}
                        disabled={unlocking}
                        className="w-full font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                        style={{ background: 'linear-gradient(135deg, #FFD700, #FFA500)', color: '#2a0000' }}
                      >
                        {unlocking ? '...' : `فتح جميع الفئات${priceSuffix(ALL_CATEGORIES_SKU, `${ALL_CATEGORIES_PRICE} AED`)}`}
                      </button>
                      <button
                        onClick={() => handleTrial(unlockPromptFor)}
                        disabled={unlocking}
                        className="w-full font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                        style={{ background: 'rgba(255,215,0,0.12)', color: '#FFD700', border: '1px solid rgba(255,215,0,0.4)' }}
                      >
                        {`جرّبها لهذه اللعبة فقط${priceSuffix(TRIAL_SKU, `${TRIAL_PRICE_ANDROID} AED`)}`}
                      </button>
                      <p className="font-tajawal text-xs mb-2" style={{ color: 'rgba(255,150,150,0.7)' }}>
                        التجربة تفتح الفئة لهذه اللعبة فقط، وتُقفل مرة أخرى بعدها
                      </p>
                      <p className="font-tajawal text-center" style={{ fontSize: 10, color: 'rgba(255,228,228,0.4)', marginTop: -4, marginBottom: 8 }}>
                        {getAppStoreCategoryName(TRIAL_SKU)}
                      </p>
                      {/* Apple (Guideline 3.1.1 / 3.1.2) wants a distinct
                          Restore button reachable from the purchase screen
                          itself, not just elsewhere on the page — this is
                          the modal App Review actually tests against. */}
                      {isRunningInIOSApp() && (
                        <>
                          <button
                            onClick={handleRestore}
                            disabled={unlocking}
                            className="w-full font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                            style={{ background: 'rgba(255,215,0,0.12)', color: '#FFD700', border: '1px solid rgba(255,215,0,0.4)' }}
                          >
                            {unlocking ? '...' : 'استعادة المشتريات السابقة'}
                          </button>
                          {restoreMessage && (
                            <p className="font-tajawal text-xs mb-2" style={{ color: '#FFD700' }}>{restoreMessage}</p>
                          )}
                        </>
                      )}
                    </>
                  ) : (
                    // Purchasing only happens through the native app's own
                    // billing (Google Play Billing on Android, StoreKit on
                    // iOS) — the website itself never takes payment (see
                    // playBillingClient.js / storeKitBillingClient.js).
                    // Anyone hitting this on the open web gets pointed at
                    // whichever store matches their device.
                    <>
                      <p className="font-tajawal text-sm mb-3" style={{ color: 'rgba(255,150,150,0.85)' }}>
                        {isLikelyIOSDevice() ? 'الشراء متاح فقط عبر تطبيق App Store' : 'الشراء متاح فقط عبر تطبيق Google Play'}
                      </p>
                      <a
                        href={isLikelyIOSDevice()
                          // TODO: replace with the real App Store URL once
                          // the app is created in App Store Connect (the
                          // numeric id only exists after that) — see
                          // ios/README.md.
                          ? 'https://apps.apple.com/app/id6814543685'
                          : 'https://play.google.com/store/apps/details?id=com.mnalwahsh.twa'}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="w-full inline-block font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                        style={{ background: '#FFD700', color: '#2a0000' }}
                      >
                        {isLikelyIOSDevice() ? 'حمّل التطبيق من App Store' : 'حمّل التطبيق من Google Play'}
                      </a>
                    </>
                  )}
                  <button
                    onClick={() => setUnlockPromptFor(null)}
                    className="w-full font-cairo text-sm py-2"
                    style={{ color: '#FF9999' }}
                  >
                    إلغاء
                  </button>
                </>
              ) : (
                <>
                  <AuthForm onSignedIn={() => { loadEntitlements(); }} />
                  <button
                    onClick={() => setUnlockPromptFor(null)}
                    className="w-full font-cairo text-sm py-2 mt-2"
                    style={{ color: '#FF9999' }}
                  >
                    إلغاء
                  </button>
                </>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Request-a-category modal */}
      <AnimatePresence>
        {showRequestModal && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            onClick={(e) => e.target === e.currentTarget && closeRequestModal()}
            style={{
              position: 'fixed', inset: 0, zIndex: 9999,
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              background: 'rgba(0,0,0,0.75)', padding: 16,
            }}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.9, opacity: 0 }}
              dir="rtl"
              style={{
                width: '100%', maxWidth: 340,
                background: 'linear-gradient(135deg, #2a0000, #140000)',
                border: '1.5px solid #FFD700',
                borderRadius: 16,
                padding: 24,
                textAlign: 'center',
                boxShadow: '0 0 30px rgba(255,215,0,0.25)',
              }}
            >
              {requestSent ? (
                <>
                  <span style={{ fontSize: 40 }}>✅</span>
                  <h3 className="font-cairo font-bold text-lg mt-2 mb-1" style={{ color: '#FFE4E4' }}>
                    تم إرسال طلبك!
                  </h3>
                  <p className="font-tajawal text-sm mb-4" style={{ color: 'rgba(255,200,200,0.8)' }}>
                    سنراجع طلبك ونتواصل معك إذا تمت إضافة الفئة
                  </p>
                  <button
                    onClick={closeRequestModal}
                    className="w-full font-cairo font-bold rounded-xl py-3"
                    style={{ background: '#FFD700', color: '#2a0000' }}
                  >
                    تم
                  </button>
                </>
              ) : (
                <>
                  <span style={{ fontSize: 32 }}>🎯</span>
                  <h3 className="font-cairo font-bold text-lg mt-1 mb-1" style={{ color: '#FFE4E4' }}>
                    اطلب فئة جديدة
                  </h3>
                  <p className="font-tajawal text-xs mb-4" style={{ color: '#FFD700' }}>
                    اقترح فئة وسنراجعها ونتواصل معك إذا أضفناها
                  </p>

                  {isSignedIn() ? (
                    <>
                      {requestError && (
                        <p className="font-tajawal text-xs mb-2" style={{ color: '#FF6666' }}>{requestError}</p>
                      )}
                      <input
                        type="text"
                        value={requestCategoryName}
                        onChange={(e) => setRequestCategoryName(e.target.value)}
                        placeholder="اسم الفئة المطلوبة"
                        className="w-full rounded-lg px-3 py-2 text-sm font-tajawal mb-2"
                        style={{ background: 'rgba(0,0,0,0.4)', border: '1px solid rgba(255,215,0,0.3)', color: '#FFE4E4' }}
                      />
                      <textarea
                        value={requestDetails}
                        onChange={(e) => setRequestDetails(e.target.value)}
                        placeholder="تفاصيل إضافية (اختياري)"
                        rows={3}
                        className="w-full rounded-lg px-3 py-2 text-sm font-tajawal mb-3"
                        style={{ background: 'rgba(0,0,0,0.4)', border: '1px solid rgba(255,215,0,0.3)', color: '#FFE4E4', resize: 'none' }}
                      />
                      <button
                        onClick={handleSendCategoryRequest}
                        disabled={requestSending}
                        className="w-full font-cairo font-bold rounded-xl py-3 mb-2 disabled:opacity-50"
                        style={{ background: '#FFD700', color: '#2a0000' }}
                      >
                        {requestSending ? '...' : 'إرسال الطلب'}
                      </button>
                      <button
                        onClick={closeRequestModal}
                        className="w-full font-cairo text-sm py-2"
                        style={{ color: '#FF9999' }}
                      >
                        إلغاء
                      </button>
                    </>
                  ) : (
                    <>
                      <AuthForm onSignedIn={() => { loadEntitlements(); }} />
                      <button
                        onClick={closeRequestModal}
                        className="w-full font-cairo text-sm py-2 mt-2"
                        style={{ color: '#FF9999' }}
                      >
                        إلغاء
                      </button>
                    </>
                  )}
                </>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
