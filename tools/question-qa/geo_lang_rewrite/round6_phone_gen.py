import random,json
exec(open('lib.py').read())
R=random.Random(31)
BR=['Apple','Samsung','Huawei','Xiaomi','Oppo','Vivo','OnePlus','Realme','Honor','Sony','Nokia','Motorola','Google','Asus','HTC','LG','BlackBerry','Nothing']
MODEL=[('iPhone','Apple',1),('Galaxy','Samsung',1),('Pixel','Google',1),('Xperia','Sony',1),('Mate','Huawei',1),('Redmi','Xiaomi',1),('Poco','Xiaomi',0),('Find X','Oppo',0),('Reno','Oppo',0),
('Nord','OnePlus',0),('Razr','Motorola',1),('Lumia','Nokia',0),('ROG Phone','Asus',0),('Zenfone','Asus',0),('Moto G','Motorola',0),('Magic','Honor',0),('Passport','BlackBerry',0),
('Phone (1)','Nothing',0),('Optimus','LG',0),('Desire','HTC',0),('X100','Vivo',0),('GT Neo','Realme',0)]
BRC=[('Apple','أمريكا',1),('Samsung','كوريا الجنوبية',1),('Huawei','الصين',1),('Xiaomi','الصين',1),('Oppo','الصين',0),('Vivo','الصين',0),('OnePlus','الصين',0),('Realme','الصين',0),('Honor','الصين',0),
('Sony','اليابان',1),('Nokia','فنلندا',0),('Motorola','أمريكا',0),('Google','أمريكا',1),('Asus','تايوان',0),('HTC','تايوان',0),('LG','كوريا الجنوبية',0),('BlackBerry','كندا',0),('Nothing','بريطانيا',0)]
BRC+= [('Meizu','الصين',0),('ZTE','الصين',0),('Lenovo','الصين',0),('Alcatel','فرنسا',0),('Sharp','اليابان',0),('Fairphone','هولندا',0),('Wiko','فرنسا',0),('Palm','أمريكا',0)]
CTRY=['فرنسا','هولندا','أمريكا','كوريا الجنوبية','الصين','اليابان','فنلندا','تايوان','كندا','بريطانيا','ألمانيا']
CHIP=[('Snapdragon','Qualcomm',0),('Exynos','Samsung',0),('Kirin','HiSilicon',0),('Dimensity','MediaTek',0),('Tensor','Google',0),('Bionic','Apple',0),('Helio','MediaTek',0)]
UI=[('One UI','Samsung'),('HarmonyOS','Huawei'),('ColorOS','Oppo'),('OxygenOS','OnePlus'),('MagicOS','Honor'),('HyperOS','Xiaomi'),('Funtouch OS','Vivo'),('EMUI','Huawei'),('MIUI','Xiaomi'),('Nothing OS','Nothing')]
def model(m):
    w=[b for b in BR if b!=m[1]];R.shuffle(w);return (f'أي شركة تنتج هواتف سلسلة «{m[0]}»؟',[m[1]]+w[:3])
def country(b):
    w=[c for c in CTRY if c!=b[1]];R.shuffle(w);return (f'إلى أي دولة تنتمي شركة {b[0]} في الأصل؟',[b[1]]+w[:3])
def chip(c):
    pool=['Qualcomm','Samsung','HiSilicon','MediaTek','Google','Apple','Intel','Nvidia'];w=[p for p in pool if p!=c[1]];R.shuffle(w)
    return (f'أي شركة تصمم معالجات «{c[0]}» للهواتف؟',[c[1]]+w[:3])
def ui(u):
    pool=sorted({x[1] for x in UI}|{'Apple','Google','Sony'});w=[p for p in pool if p!=u[1]];R.shuffle(w)
    return (f'أي شركة تطور واجهة «{u[0]}» لهواتفها؟',[u[1]]+w[:3])

IPH=[('iPhone 3G',2008),('iPhone 4',2010),('iPhone 5',2012),('iPhone 5s',2013),('iPhone 6',2014),('iPhone 7',2016),('iPhone X',2017),('iPhone 11',2019),('iPhone 12',2020),('iPhone 13',2021),('iPhone 14',2022),('iPhone 15',2023)]
GAL=[('Galaxy S2',2011),('Galaxy S3',2012),('Galaxy S4',2013),('Galaxy S5',2014),('Galaxy S6',2015),('Galaxy S7',2016),('Galaxy S8',2017),('Galaxy S9',2018),('Galaxy S10',2019),('Galaxy S20',2020),('Galaxy S21',2021),('Galaxy S22',2022),('Galaxy S23',2023)]
def yr(m):
    y=m[1];w=set()
    while len(w)<3:
        v=y+R.choice([-3,-2,-1,1,2,3])
        if v!=y and 2007<=v<=2024: w.add(v)
    return (f'في أي عام صدر هاتف {m[0]}؟',[str(y)]+[str(x) for x in w])
FEAT=[('أول آيفون يدعم المساعد الصوتي سيري','iPhone 4S'),('أول آيفون بشاشة ريتينا','iPhone 4'),('أول آيفون بمنفذ لايتنينغ','iPhone 5'),('أول آيفون بتقنية 3D Touch','iPhone 6s'),('أول آيفون بلا منفذ سماعة 3.5 ملم','iPhone 7'),('أول آيفون بمنفذ USB-C','iPhone 15'),('أول آيفون بتقنية Face ID','iPhone X'),('أول آيفون بالجزيرة المتفاعلة','iPhone 14 Pro'),('أول آيفون بزر الإجراء Action','iPhone 15 Pro'),('أول آيفون بشحن لاسلكي','iPhone 8')]
ALLI=['iPhone 4','iPhone 4S','iPhone 5','iPhone 5s','iPhone 6','iPhone 6s','iPhone 7','iPhone 8','iPhone X','iPhone 11','iPhone 12','iPhone 14 Pro','iPhone 15','iPhone 15 Pro']
def feat(f):
    w=[x for x in ALLI if x!=f[1] and len(x.split())==len(f[1].split())];R.shuffle(w);return (f'ما {f[0]}؟',[f[1]]+w[:3])

hand='''## 200
ما اسم نظام التشغيل الذي تنتجه أبل لهواتفها؟|iOS|Android|HarmonyOS|Symbian
ما اسم المساعد الصوتي في هواتف آيفون؟|Siri|Alexa|Bixby|Cortana
ما اسم المتجر الرسمي للتطبيقات في هواتف آيفون؟|App Store|Google Play|Galaxy Store|AppGallery
ما اسم المتجر الرسمي للتطبيقات في هواتف أندرويد؟|Google Play|App Store|Windows Store|Ovi Store
ما اسم مساعد غوغل الصوتي؟|Google Assistant|Siri|Alexa|Bixby
ما اسم المساعد الصوتي لدى سامسونج؟|Bixby|Siri|Alexa|Cortana
ما اسم ميزة فتح الهاتف ببصمة الوجه من أبل؟|Face ID|Touch ID|Pixel ID|Iris ID
ما اسم ميزة فتح الهاتف ببصمة الإصبع من أبل؟|Touch ID|Face ID|Pixel ID|Iris ID
ما اسم تقنية الدفع بالتلامس عبر الهاتف؟|NFC|HDMI|VGA|SIM
ما اسم الشريحة التي تضعها داخل الهاتف لتتصل بالشبكة؟|SIM|SSD|GPU|RAM
ما اسم الذاكرة المؤقتة التي تؤثر على سرعة الهاتف؟|RAM|SIM|GPU|NFC
ما اسم مقبس الشحن الحديث الشائع في أغلب الهواتف؟|USB-C|VGA|HDMI|DVI
ما اسم الشاشة الأكثر شيوعاً في الهواتف الراقية؟|AMOLED|CRT|Plasma|Nixie
ما اسم الأداة التي تحميك من خدش الشاشة؟|واقي الشاشة|الغلاف|الشاحن|السماعة
ما اسم الجهاز الذي ينقل الصوت لاسلكياً من الهاتف إلى الأذن؟|سماعة بلوتوث|مكبر صوت|ميكروفون|شاحن
ما اسم الميزة التي تأخذ صورة لنفسك بالكاميرا الأمامية؟|سيلفي|بانوراما|مقطع|بث
ما اسم الصورة التي تلتقط مشهداً عريضاً بتحريك الهاتف؟|بانوراما|سيلفي|ماكرو|مقطع
ما اسم التطبيق الأشهر لمحادثات الهواتف التابع لميتا؟|WhatsApp|Telegram|Signal|Line
ما اسم الشركة المصنعة لهواتف آيفون؟|Apple|Samsung|Google|Sony
ما اسم الشركة المصنعة لهواتف غالاكسي؟|Samsung|Apple|Google|Sony
ما اسم الشركة المصنعة لهواتف بكسل؟|Google|Apple|Samsung|Sony
ما اسم هاتف سامسونج القابل للطي؟|Galaxy Z Fold|Galaxy S Ultra|Galaxy Note|Galaxy A
ما اسم هاتف أبل الذي أطلق عام 2007؟|iPhone|iPad|iPod|iMac
ما اسم الشاحن الذي يعمل بدون سلك؟|الشاحن اللاسلكي|الشاحن السريع|الشاحن الجداري|الشاحن الخارجي
ما اسم الميزة التي تدور بها الشاشة حسب اتجاه الهاتف؟|التدوير التلقائي|الوضع الليلي|الوضع الصامت|وضع الطيران
ما اسم الوضع الذي يوقف الشبكات أثناء السفر بالطائرة؟|وضع الطيران|الوضع الليلي|وضع الصمت|وضع التوفير
ما اسم الشبكات التي تأتي بعد الجيل الرابع؟|5G|3G|2G|1G
## 400
ما اسم الميزة التي تسمح بوضع شريحتين في هاتف واحد؟|Dual SIM|Dual Core|Dual Lens|Dual Boot
ما اسم الشريحة الافتراضية الرقمية بدل الشريحة المادية؟|eSIM|microSD|NFC|SSD
ما اسم الطبقة الزجاجية التي تحمي شاشات الهواتف من الخدش؟|Gorilla Glass|Diamond Glass|Power Glass|Bullet Glass
ما اسم الميزة التي تقلل اهتزاز الصورة بصرياً؟|OIS|OLED|NFC|SIM
ما اسم ميزة الجزيرة المتفاعلة في آيفون 14 برو؟|Dynamic Island|Notch|Punch Hole|Bezel
ما اسم الشاشة التي تصدر الضوء من كل بكسل دون إضاءة خلفية؟|OLED|LCD|TFT|IPS
ما معنى الاختصار PPI في الشاشات؟|عدد البكسلات في البوصة|عدد الصور في الثانية|عدد الألوان الأساسية|عدد المعالجات الداخلية
ما اسم معدل تحديث الشاشة الذي يعني 120 مرة في الثانية؟|120Hz|120GB|120MP|120mAh
ما وحدة قياس سعة بطارية الهاتف؟|mAh|GHz|MP|PPI
ما وحدة قياس دقة الكاميرا؟|ميغابكسل|ميغابايت|ميغاهرتز|ميغابت
ما معيار الشحن اللاسلكي الأشهر؟|Qi|Wi-Fi|NFC|LTE
ما الاسم التجاري لتقنية الشحن السريع من كوالكوم؟|Quick Charge|VOOC|SuperVOOC|Warp Charge
ما اسم نظام هواوي بديل أندرويد؟|HarmonyOS|Tizen|KaiOS|WebOS
ما اسم نظام التشغيل الذي استخدمته نوكيا قبل أندرويد؟|Symbian|iOS|Tizen|Palm OS
ما اسم الهاتف الشهير الذي يملك بطارية تدوم أياماً وصلابة أسطورية من نوكيا؟|Nokia 3310|Nokia N95|Nokia 1100|Nokia 8800
ما اسم أول هاتف أندرويد تجارياً؟|HTC Dream|Galaxy S|Nexus One|Moto Droid
ما اسم هاتف أبل الذي قدّم بصمة الإصبع؟|iPhone 5s|iPhone 4|iPhone 6|iPhone 3GS
ما اسم المنصة التي طورتها غوغل لدفع الهاتف؟|Google Pay|Apple Pay|Samsung Pay|Alipay
## 600
في أي عام أعلنت أبل عن أول آيفون؟|2007|2005|2008|2010
في أي عام صدر أول هاتف أندرويد تجارياً؟|2008|2006|2010|2012
في أي عام أطلقت غوغل أول هاتف بكسل؟|2016|2014|2018|2019
في أي عام أطلقت سامسونج أول جهاز غالاكسي إس؟|2010|2008|2012|2014
في أي عام أطلقت أبل متجر التطبيقات؟|2008|2007|2010|2012
في أي عام أطلقت أبل ميزة Face ID؟|2017|2015|2019|2013
ماذا يعني اختصار UFS في ذاكرة الهواتف؟|Universal Flash Storage|Ultra Fast Storage|Unified File System|USB Flash System
ماذا يعني اختصار OIS في الكاميرات؟|Optical Image Stabilization|Output Image Sensor|Open Image System|Optical Icon Sync
ماذا يعني اختصار LTPO في الشاشات؟|Low-Temperature Polycrystalline Oxide|Large Tone Pixel Output|Low-Tension Power Optimization|Light Touch Panel Option
ماذا يعني الاختصار VoLTE؟|Voice over LTE|Video over LTE|Volume of LTE|Voltage of LTE
ماذا يعني الاختصار IP68 في الهواتف؟|مقاومة الغبار والماء|مقاومة الكسر والسقوط|سرعة الشحن العالية|دقة الشاشة الفائقة
ماذا يعني الاختصار NFC؟|Near Field Communication|Network File Control|New Flash Card|Native Fiber Connection
من مؤسس شركة شاومي؟|لي جون|ريد هاستينغز|جاك ما|رن تشنغفاي
من مؤسس شركة هواوي؟|رن تشنغفاي|لي جون|بوني ما|جاك ما
من مؤسس شركة أبل مع ستيف وزنياك؟|ستيف جوبز|بيل غيتس|جيف بيزوس|لاري بيج
من المصمم الصناعي الذي صمم آيفون الأول مع أبل؟|جوناثان آيف|ديتر رامز|فيليب ستارك|هارتموت إسلنغر
ما الشركة التي ابتكرت نظام أندرويد قبل أن تشتريها غوغل؟|Android Inc|Danger Inc|Palm Inc|Symbian Ltd
من مؤسس شركة أندرويد؟|آندي روبين|لاري بيج|ستيف جوبز|سيرجي برين
أي شركة اشترت قطاع الهواتف في شركة ألكاتيل؟|TCL|ZTE|Huawei|Oppo
ما الشركة التي اشترت قسم الهواتف في نوكيا عام 2014؟|Microsoft|Google|Samsung|Apple
ما اسم الشركة التي أسسها آندي روبين بعد خروجه من غوغل؟|Essential|Nothing|Nextbit|Razer
ما اسم أول هاتف ذكي من آي بي إم عام 1994؟|Simon|Newton|Palm Pilot|Treo
ما اسم المعالج الذي استخدمته أبل أول مرة في آيفون 5s بمعمارية 64 بت؟|A7|A6|A8|A5
ما اسم أول آيفون يدعم الجيل الخامس؟|iPhone 12|iPhone 11|iPhone X|iPhone 8
'''
H=parse(hand)
T={}
for k in (200,400,600):
    L=[x for x in H[k] if not problems(*x)];seen={_n(q) for q,_ in L}
    cands=[]
    if k==200: cands=[model(m) for m in MODEL if m[2]]+[country(b) for b in BRC if b[2]]+[yr(m) for m in IPH[:3]]
    if k==400: cands=[model(m) for m in MODEL if not m[2]]+[country(b) for b in BRC if not b[2]]+[chip(c) for c in CHIP]+[feat(f) for f in FEAT[:5]]+[yr(m) for m in IPH[3:7]]
    if k==600: cands=[ui(u) for u in UI]+[feat(f) for f in FEAT[5:]]+[yr(m) for m in IPH[7:]+GAL]
    R.shuffle(cands)
    for q,o in cands:
        if len(L)>=60: break
        if problems(q,o) or _n(q) in seen: continue
        seen.add(_n(q));L.append((q,o))
    T[k]=L;print(k,len(L),len(H[k]),len([x for x in H[k] if not problems(*x)]))
json.dump({str(k):v for k,v in T.items()},open('phone_pool.json','w'),ensure_ascii=False)
for k in H:
    for q,o in H[k]:
        p=problems(q,o)
        if p: print('BAD',q[:40],p[0][:40])
