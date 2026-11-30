import random,math,json
exec(open('lib.py').read())
R=random.Random(23)
def ri(a,b): return R.randint(a,b)
def fmt(v):
    if isinstance(v,float):
        return str(int(v)) if v==int(v) else ('%g'%round(v,2))
    return str(v)
def pack(q,ans,wr):
    ws=[]
    for w in wr:
        if w!=ans and w not in ws and (not isinstance(w,(int,float)) or w>=0 or ans<0): ws.append(w)
    k=1
    while len(ws)<3:
        c=ans+R.choice([1,-1,2,-2,5,-5,10])*k
        if c!=ans and c not in ws and (c>=0 or ans<0): ws.append(c)
        k+=0
        if len(ws)<3: k=R.choice([1,2])
    return (q,[fmt(ans)]+[fmt(w) for w in ws[:3]])
T={200:[],400:[],600:[]}
def e_add():
    a,b=ri(21,89),ri(21,89);return pack(f'كم يساوي {a} + {b}؟',a+b,[a+b+10,a+b-10,a+b+1])
def e_sub():
    a=ri(60,99);b=ri(11,49);return pack(f'كم يساوي {a} − {b}؟',a-b,[a-b+10,a-b-10,b-a if b>a else a-b+1])
def e_mul():
    a,b=ri(3,12),ri(3,12);return pack(f'كم يساوي {a} × {b}؟',a*b,[a*b+a,a*b-b,a*(b+1)])
def e_div():
    b=ri(3,12);c=ri(3,12);return pack(f'كم يساوي {b*c} ÷ {b}؟',c,[c+1,c-1,b])
def e_half():
    a=ri(20,99)*2;return pack(f'كم يساوي نصف {a}؟',a//2,[a//2+10,a//4,a//2-1])
def e_pct10():
    a=ri(2,40)*10;return pack(f'كم يساوي 10% من {a}؟',a//10,[a//5,a//100 if a>=100 else 1,a//2])
def e_pct50():
    a=ri(5,50)*4;return pack(f'كم يساوي 25% من {a}؟',a//4,[a//2,a//5,a//10])
def e_eq():
    x=ri(3,15);a=ri(2,9);b=ri(3,30);return pack(f'إذا كان {a}س + {b} = {a*x+b}، فكم قيمة س؟',x,[a*x+b-b,x+1,x-1 if x>1 else x+2])
def e_sq():
    a=ri(4,15);return pack(f'ما محيط مربع طول ضلعه {a} سم؟',4*a,[a*a,2*a,3*a])
def e_dd():
    a=ri(3,15);return pack(f'كم يساوي ضعف العدد {a*3}؟',a*6,[a*3+3,a*9,a*5])
def m_two():
    a,b=ri(4,15),ri(4,15);c=ri(5,max(5,a*b-1));return pack(f'كم يساوي {a} × {b} − {c}؟',a*b-c,[a*b+c,(a-b)*c if a>b else a*b-c+10,a*(b-c) if b>c else a*b-c-10])
def m_pct():
    p=R.choice([15,35,45,12,30,60]);a=R.choice([40,60,80,120,200,300]);v=a*p//100
    return pack(f'كم يساوي {p}% من {a}؟',v,[v*2,a-v,v+10])
def m_frac():
    d=R.choice([3,4,5,8]);n=R.randint(2,d-1);k=ri(3,15);a=d*k;v=n*k
    return pack(f'كم يساوي {n}/{d} من {a}؟',v,[k,a-v,v+k])
def m_eq():
    a=ri(3,9);b=ri(5,40);x=ri(b//a+2,b//a+14);return pack(f'إذا كان {a}س − {b} = {a*x-b}، فكم قيمة س؟',x,[x+1,x-1,a*x-b+b])
def m_avg():
    xs=[ri(10,60) for _ in range(3)];s=sum(xs)
    while s%3: xs[0]+=1;s+=1
    return pack(f'ما متوسط الأعداد {xs[0]} و{xs[1]} و{xs[2]}؟',s//3,[s//3+2,s//3-3,s//2])
def m_root():
    a=ri(11,25);return pack(f'ما الجذر التربيعي للعدد {a*a}؟',a,[a+1,a-1,a*2])
def m_rect():
    l,w=ri(6,25),ri(3,12);return pack(f'ما مساحة مستطيل طوله {l} سم وعرضه {w} سم؟',l*w,[2*(l+w),l+w,l*w+l])
def m_disc():
    p=R.choice([20,25,30,40]);a=R.choice([200,300,400,500,800]);d=a*p//100
    return pack(f'سعر سلعة {a} ريالاً وعليها خصم {p}%، فكم سعرها بعد الخصم؟',a-d,[d,a-d+d//2,a+d])
def m_ratio():
    a,b=ri(2,5),ri(2,5)
    while a==b: b=ri(2,5)
    k=ri(3,12);t=(a+b)*k;return pack(f'قُسم مبلغ {t} ريالاً بين شخصين بنسبة {a}:{b}، فكم نصيب الأول؟',a*k,[b*k,t//2,a*k+k])
def m_tri():
    b,h=ri(4,20)*2,ri(3,15);return pack(f'ما مساحة مثلث قاعدته {b} سم وارتفاعه {h} سم؟',b*h//2,[b*h,b+h,b*h//4 if b*h%4==0 else b*h//2+3])
def m_speed():
    v=ri(4,15)*10;t=ri(2,6);return pack(f'سيارة سرعتها {v} كم/س، فكم كيلومتراً تقطع في {t} ساعات؟',v*t,[v+t,v*(t+1),v*t-v])
def h_eq2():
    x=ri(4,20);a=ri(3,8);b=ri(1,a-1);c=ri(2,30);return pack(f'إذا كان {a}س + {c} = {'' if b==1 else b}س + {(a-b)*x+c}، فكم قيمة س؟',x,[x+2,x-2,(a-b)*x+c])
CH=[0]
def h_chg():
    CH[0]+=1
    if CH[0]>3: return None
    p=R.choice([10,20,25,50]);q=R.choice([10,20,25,50]);base=1000
    v=base*(100+p)*(100-q)//10000;ch=v-base
    if base*(100+p)*(100-q)%10000: return None
    return pack(f'ارتفع سعر سلعة {p}% ثم انخفض السعر الجديد {q}%؛ فإذا كان السعر الأصلي 1000 فكم أصبح السعر؟',v,[base+base*(p-q)//100,base-base*q//100,v+20])
def h_pow():
    a=R.choice([2,3,4,5]);n=R.randint(4,8) if a==2 else R.randint(3,5);return pack(f'كم يساوي {a} أس {n}؟',a**n,[a*n,a**(n-1),a**n+a])
def h_pyth():
    t=R.choice([(3,4,5),(5,12,13),(8,15,17),(7,24,25),(20,21,29),(9,40,41)]);k=R.choice([1,2,3]);a,b,c=[x*k for x in t]
    return pack(f'مثلث قائم ضلعاه القائمان {a} و{b} سم، فكم طول وتره؟',c,[a+b,c+k,b-a+c])
def h_comb():
    n=ri(5,9);return pack(f'بكم طريقة يمكن اختيار لجنة من شخصين من بين {n} أشخاص؟',n*(n-1)//2,[n*(n-1),n*2,n+n-1])
def h_gcd():
    g=ri(3,12);a,b=R.sample([2,3,4,5,7],2);return pack(f'ما القاسم المشترك الأكبر للعددين {g*a} و{g*b}؟',g,[g*a*b,g*2 if g*2<g*a else g+1,g+2])
def h_lcm():
    a,b=R.sample([4,6,8,9,10,12,15],2);l=a*b//math.gcd(a,b);return pack(f'ما المضاعف المشترك الأصغر للعددين {a} و{b}؟',l,[a*b if a*b!=l else l+a,l+a,l//2 if l%2==0 else l+1])
def h_sum():
    n=ri(10,30);return pack(f'ما مجموع الأعداد الصحيحة من 1 إلى {n}؟',n*(n+1)//2,[n*n,n*(n+1),n*(n-1)//2])
def h_int():
    p=R.choice([1000,2000,5000]);r=R.choice([4,5,6,8]);t=R.choice([2,3,5]);v=p*r*t//100
    return pack(f'ما الفائدة البسيطة على مبلغ {p} ريال بنسبة {r}% سنوياً لمدة {t} سنوات؟',v,[v+p,p*r//100,v*2])
def h_rem():
    d=ri(5,12);q=ri(8,30);r=ri(1,d-1);n=d*q+r;return pack(f'ما باقي قسمة العدد {n} على {d}؟',r,[q,d-r,r+1 if r+1<d else r-1])
def h_work():
    a=R.choice([6,10,12,15,20]);b=R.choice([3,4,5,6,10,12,30]);
    if a==b: b=a*2
    from fractions import Fraction
    t=Fraction(a*b,a+b)
    if t.denominator!=1: return None
    return pack(f'ينجز عامل عملاً في {a} ساعات وآخر في {b} ساعات، فكم ساعة يلزمهما معاً؟',int(t),[int(t)+1,(a+b)//2,a+b])
def h_circ():
    r=ri(3,14);return pack(f'ما مساحة دائرة نصف قطرها {r} سم بدلالة π؟',f'{r*r}π',[f'{2*r}π',f'{r}π',f'{r*r*2}π']) if False else None
def h_two():
    b=ri(11,25);a=ri(b+1,32);return pack(f'ما ناتج {a}² − {b}²؟',a*a-b*b,[(a-b)**2,a*a+b*b,a*a-b])
H={200:[e_add,e_sub,e_mul,e_div,e_half,e_pct10,e_pct50,e_eq,e_sq,e_dd],
   400:[m_two,m_pct,m_frac,m_eq,m_avg,m_root,m_rect,m_disc,m_ratio,m_tri,m_speed],
   600:[h_eq2,h_chg,h_pow,h_pyth,h_comb,h_gcd,h_lcm,h_sum,h_int,h_rem,h_work,h_two]}
seen=set()
for k in (200,400,600):
    n=0;i=0
    while len(T[k])<60 and i<20000:
        i+=1
        f=H[k][n%len(H[k])];n+=1
        r=f()
        if not r: continue
        q,o=r
        if problems(q,o) or _n(q) in seen or len(set(o))<4: continue
        seen.add(_n(q));T[k].append((q,o))
    print(k,len(T[k]))
json.dump({str(k):v for k,v in T.items()},open('math_pool.json','w'),ensure_ascii=False)
for k in T: print(k,[x[0] for x in T[k][:6]])
