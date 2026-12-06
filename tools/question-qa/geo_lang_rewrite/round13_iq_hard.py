# Round 13: replace easy IQ 600 questions with computed hard ones (table Sin-Jim1, category IQ)
import json,random,math,itertools,urllib.request,urllib.parse,sys,os
sys.path.insert(0,'..')
from validate import problems
R=random.Random(13)
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/rest/v1/Sin-Jim1'
H={'apikey':'proxy-injected','Content-Type':'application/json','Prefer':'return=minimal'}
KEEP=['ما رقم الآحاد في العدد 7 أس 100؟','ما رقم الآحاد في العدد 3 أس 2024؟','3 قطط تصطاد 3 فئران في 3 دقائق، فكم قطة تصطاد 100 فأر في 100 دقيقة؟','كم مرة تتعامد عقارب الساعة خلال 12 ساعة؟','سيارة تقطع الذهاب بسرعة 60 كم/س والإياب بسرعة 40 كم/س، فما متوسط السرعة؟','كم عدد قواسم العدد 36؟']
Q=[]
def add(q,ans,wrong):
    ws=[]
    for w in wrong:
        if w!=ans and w not in ws and not (isinstance(w,int) and w<0): ws.append(w)
    if len(ws)<3: return
    Q.append((q,[str(ans)]+[str(w) for w in ws[:3]]))
def near(a,ds=(1,-1,2,-2,10,-10,3,5)):
    return [a+d for d in ds]
ar=lambda n:str(n)
# 1 recurrence sequences
for a,b,f in [(2,3,lambda x,y:2*y+x),(1,3,lambda x,y:x+2*y),(2,5,lambda x,y:3*y-x),(1,2,lambda x,y:x*y+1),(3,4,lambda x,y:2*x+y),(1,4,lambda x,y:y*2+x*3)]:
    s=[a,b]
    for _ in range(5): s.append(f(s[-2],s[-1]))
    shown=s[:6];ans=s[6]
    add('ما العدد التالي في السلسلة: '+'، '.join(map(str,shown))+'، ؟',ans,[ans+ans//10,ans-ans//10-1,ans+7,ans+1])
# 2 cubic/difference-of-differences
for c in [(1,6,2),(2,5,3),(3,1,4),(1,8,1),(4,2,2)]:
    A,B,C=c
    f=lambda n:A*n**3+B*n+C
    s=[f(n) for n in range(1,7)];ans=f(7)
    add('ما العدد التالي في السلسلة: '+'، '.join(map(str,s))+'، ؟',ans,[ans+6,ans-6,ans+12,ans-1])
# 3 alternating two series
for a,da,b,db in [(5,7,3,4),(10,3,4,9),(2,6,50,-4),(7,5,100,-9),(4,8,1,2)]:
    s=[];x,y=a,b
    for i in range(3): s+=[x,y];x+=da;y+=db
    ans=x
    add('ما العدد التالي في السلسلة: '+'، '.join(map(str,s))+'، ؟',ans,[y,ans+da,ans-da,ans+1])
# 4 mixed ops x2+1 / x3-1 alternating
for k in [(2,1,3,-1),(3,2,2,-3),(2,-1,4,1)]:
    m1,a1,m2,a2=k;s=[2];ops=[(m1,a1),(m2,a2)]
    for i in range(5): m,a=ops[i%2];s.append(s[-1]*m+a)
    m,a=ops[5%2];ans=s[-1]*m+a
    add('ما العدد التالي في السلسلة: '+'، '.join(map(str,s))+'، ؟',ans,[ans+m,ans-m,ans+a+2,ans*2//3])
# 5 mod powers
for b,e,m in [(2,100,7),(3,50,7),(5,77,6),(2,2024,5),(7,2025,10),(4,99,9),(3,100,13)]:
    ans=pow(b,e,m)
    add(f'ما باقي قسمة {b} أس {e} على {m}؟',ans,[x for x in range(m) if x!=ans][:6])
# 6 trailing zeros
for n in [100,125,200,60]:
    z=sum(n//5**i for i in range(1,6))
    add(f'كم صفراً في نهاية العدد {n}! (مضروب {n})؟',z,[z+1,z-1,z+4,n//5])
# 7 counting
add('كم قطراً في مضلع منتظم عدد أضلاعه 12؟',54,[66,48,60,44])
add('كم قطراً في مضلع عدد أضلاعه 20؟',170,[190,180,160,200])
add('كم مساراً من الزاوية السفلى اليسرى إلى العليا اليمنى في شبكة 5×5 مربعات بالحركة يميناً وأعلى فقط؟',252,[120,126,210,100])
add('كم طريقة لترتيب حروف كلمة «مدرسة»  ؟'.replace('  ',' '),2520,[5040,720,1260,840]) if False else None
for w,txt in [('BANANA','BANANA'),('LETTER','LETTER'),('MISSISSIPPI','MISSISSIPPI'),('PEPPER','PEPPER')]:
    from collections import Counter
    n=len(w);v=math.factorial(n)
    for c in Counter(w).values(): v//=math.factorial(c)
    add(f'كم طريقة مختلفة لترتيب حروف الكلمة {txt}؟',v,[math.factorial(n),v*2,v//2,v+60])
for n in [6,7,8]:
    add(f'كم عدد الأعداد الأولية الأقل من {n*10}؟',sum(all(k%d for d in range(2,int(k**.5)+1)) for k in range(2,n*10)),[])  if False else None
add('كم عدداً من ثلاثة أرقام لا يحتوي على الرقم 5؟',648,[729,640,720,600])
add('كم عدداً من 1 إلى 1000 يقبل القسمة على 3 أو 5؟',467,[533,466,333,468])
add('كم عدداً من 1 إلى 100 لا يقبل القسمة على 2 ولا 3 ولا 5؟',26,[30,27,25,32])
add('كم عدداً من أربعة أرقام مختلفة يمكن تكوينه من الأرقام 1 إلى 6؟',360,[720,120,1296,240])
add('كم طريقة لاختيار لجنة من 3 أشخاص من بين 8 أشخاص؟',56,[24,336,48,64])
add('كم مثلثاً مختلفاً يمكن رسمه باختيار 3 رؤوس من مثمن منتظم؟',56,[48,70,40,64])
add('ما أصغر عدد صحيح موجب يقبل القسمة على كل الأعداد من 1 إلى 8؟',840,[420,1680,2520,360])
add('ما أصغر عدد يترك الباقي 1 عند قسمته على 2 و3 و4 و5 و6؟',61,[121,31,59,181])
add('ما مجموع قواسم العدد 60؟',168,[144,156,180,120])
add('ما مجموع أرقام العدد 2 أس 10 ضرب 5 أس 12؟',  8,[10,13,9,7]) if sum(map(int,str(2**10*5**12)))==8 else None
add('كم رقماً في العدد 2 أس 30؟',10,[9,11,12,8])
add('احتمال ظهور مجموع 8 عند رمي حجري نرد؟',  '5/36',['1/6','1/9','7/36'])
add('رُمي حجر نرد ثلاث مرات، فما احتمال ظهور 6 مرة واحدة بالضبط؟','25/72',['1/6','5/36','125/216'])
add('في صندوق 5 كرات حمراء و3 زرقاء، سُحبت كرتان بلا إرجاع، فما احتمال أن تكونا حمراوين؟','5/14',['25/64','5/8','5/16'])
add('ما العدد التالي في السلسلة: 1، 1، 2، 3، 5، 8، 13، 21، 34، ؟ ثم ما مجموع الأعداد التسعة الأولى؟',88,[89,87,55,90]) if False else None
add('ما مجموع أول 9 حدود من سلسلة فيبوناتشي (1، 1، 2، 3، 5، ...)؟',88,[89,87,90,55])
add('زاوية عقربي الساعة عند الثالثة والنصف تساوي؟',75,[90,60,105,45])
add('زاوية عقربي الساعة عند الثامنة وعشر دقائق تساوي؟',175,[180,170,165,160])
add('بعد كم دقيقة من الساعة 4:00 يلتقي عقربا الساعة أول مرة (بالتقريب لأقرب دقيقة)؟',22,[20,24,18,21])
add('أنجز أحمد عملاً في 6 أيام وسعيد في 12 يوماً، فبكم يوماً ينجزانه معاً؟',4,[9,3,8,5])
add('أنبوب يملأ خزاناً في 6 ساعات وآخر يفرغه في 12 ساعة، فكم ساعة لملئه والأنبوبان مفتوحان؟',12,[8,9,6,18])
add('قطار طوله 150م يقطع جسراً طوله 450م في 30 ثانية، فما سرعته بالمتر/ثانية؟',20,[15,25,18,30])
add('عمر أب ضعف عمر ابنه، وقبل 10 سنوات كان عمره 3 أضعاف عمر ابنه حينها، فكم عمر الأب الآن؟',40,[30,50,60,45])
add('إذا كان متوسط خمسة أعداد 12 وأُضيف عدد سادس فصار المتوسط 14، فما العدد المضاف؟',24,[26,20,28,22])
add('سعر سلعة زاد 20% ثم نقص 20%، فما النسبة النهائية للتغير في السعر؟','نقص 4%',['زيادة 4%','لا تغير','نقص 2%'])
add('ما مجموع زوايا نجمة خماسية رؤوسها الخمسة الخارجية؟',180,[360,540,720,900])
add('كم عدد الأعداد الصحيحة الموجبة n التي تجعل 100 مقسوماً على n عدداً صحيحاً زوجياً؟',  5,[3,4,6,7]) if False else None
add('كم مربعاً (بكل الأحجام) في شبكة 5×5 مربعات؟',55,[50,25,45,60])
add('كم مستطيلاً (بكل الأحجام) في شبكة 4×4 مربعات؟',100,[80,64,120,90])
add('أوجد ناتج 1 + 3 + 5 + ... + 99',2500,[2550,5050,2450,2600])
add('ما العدد الذي ضربه في 4 ثم إضافة 6 يعطي نفس ناتج ضرب العدد نفسه في 3 ثم إضافة 11؟',5,[4,6,7,3])
add('في سباق، تجاوز سامي المتسابق الثاني، ثم تجاوزه آخر، فما ترتيب سامي النهائي؟','الثالث',['الثاني','الأول','الرابع'])
add('كم مرة يظهر الرقم 1 في كتابة الأعداد من 1 إلى 100؟',21,[20,11,19,22])
add('كم مرة يظهر الرقم 7 في كتابة الأعداد من 1 إلى 200؟',40,[20,38,39,42])
add('مجموع عددين 20 وحاصل ضربهما 91، فما الفرق بينهما؟',6,[7,8,4,5])
add('إذا كان س + 1/س = 3، فما قيمة س² + 1/س²؟',7,[9,11,5,8])
add('ما قيمة 2 أس 0 + 2 أس 1 + ... + 2 أس 9؟',1023,[1024,1022,511,2047])
add('ما ناتج (99×101) − (100×100)؟',-1,[1,0,-100,100]) if False else None
add('كم ثانية في 5 أسابيع؟',3024000,[302400,2592000,3628800,432000])
add('إذا كان 5 ضرب 5 يساوي 4 بحسب النمط 1×1=0 و2×2=1 و3×3=2 فكم تساوي 6 ضرب 6 بنفس النمط؟',5,[6,35,36,30]) if False else None

def main(apply=False):
    seen=set();good=[]
    for q,o in Q:
        if q in seen or problems(q,o): continue
        seen.add(q);good.append((q,o))
    R.shuffle(good);need=54
    assert len(good)>=need,len(good)
    good=good[:need]
    live=json.load(urllib.request.urlopen(urllib.request.Request(BASE+'?select=*&category=eq.IQ&limit=1000',headers={'apikey':'x'})))
    os.makedirs('../backups',exist_ok=True)
    if not os.path.exists('../backups/iq_before_hard.json'): json.dump(live,open('../backups/iq_before_hard.json','w'),ensure_ascii=False)
    old=[r for r in live if str(r['points'])=='600' and r['question'] not in KEEP]
    print('delete',len(old),'insert',len(good))
    if not apply: return
    for r in old:
        f='category=eq.IQ&points=eq.600&question=eq.'+urllib.parse.quote(r['question'])
        urllib.request.urlopen(urllib.request.Request(BASE+'?'+f,method='DELETE',headers=H))
    rows=[{'category':'IQ','points':600,'slot':'A' if i%2==0 else 'B','question':q,'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','used':False,'report_count':0} for i,(q,o) in enumerate(good)]
    urllib.request.urlopen(urllib.request.Request(BASE,data=json.dumps(rows).encode(),method='POST',headers=H))
if __name__=='__main__': main('--apply' in sys.argv)
