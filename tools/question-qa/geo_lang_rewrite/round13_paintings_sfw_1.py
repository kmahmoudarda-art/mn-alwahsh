# Replace nude/partly-nude paintings (indices 0,3,7,15,26,30,34,45,46,48,51,58,60,69 of the لوحات مشهورة rows)
# with non-nude famous paintings. Images were downloaded from Wikimedia Commons into /tmp/w/n/<idx>.jpg (0 -> 0v.jpg).
import json,urllib.request,urllib.parse
BASE='https://cqqeyvhofbnvjemoihca.supabase.co'
H={'apikey':'proxy-injected'}
Q_PAINTER='من رسم هذه اللوحة؟'; Q_TITLE='ما اسم هذه اللوحة؟'
NEW={
 0:(Q_PAINTER,['يان فان آيك','روجير فان دير فيدن','هانس ممنلنغ','بيتر بروغل']),
 3:(Q_TITLE,['عبور واشنطن لنهر ديلاوير','نابليون يعبر جبال الألب','موت الجنرال وولف','الثالث من مايو']),
 7:(Q_PAINTER,['إدغار ديغا','بيير أوغست رينوار','كلود مونيه','بول سيزان']),
 15:(Q_PAINTER,['جوزيف رايت','ويليام هوغارث','توماس غينزبره','جورج ستابز']),
 26:(Q_TITLE,['رقصة طاحونة غاليت','الرقص في بوجيفال','غداء حفلة القوارب','فتاة تحمل مرشة']),
 30:(Q_TITLE,['مطر وبخار وسرعة','سفينة تجارة العبيد','عاصفة ثلجية بخارية','حريق مجلسي اللوردات']),
 34:(Q_PAINTER,['كلود مونيه','إدغار ديغا','ألفريد سيسلي','كاميل بيسارو']),
 45:(Q_TITLE,['أحد في غراند جات','المستحمون في أسنيير','قناة ميناء غرافلين','مشهد الاستعراض الصاخب']),
 46:(Q_PAINTER,['جوزيبي أركيمبولدو','بيتر بول روبنز','أنطوني فان دايك','لوكاس كراناخ']),
 48:(Q_TITLE,['عرس في قانا','العشاء في عماوس','زواج العذراء','وليمة بيت ليفي']),
 51:(Q_TITLE,['حقل القمح مع الغربان','غرفة النوم في آرل','ليلة النجوم فوق الرون','شجرة اللوز المزهرة']),
 58:(Q_TITLE,['غرفة النوم','آكلو البطاطس','الكروم الحمراء','مقهى الليل']),
 60:(Q_TITLE,['صورة الدكتور غاشيه','صورة مدام إكس','صورة أرنولفيني','صورة جوزيف رولان']),
 69:(Q_TITLE,['السفراء الفرنسيان','وصيفات الشرف','صورة أرنولفيني','الفارس الضاحك']),
}
rows=json.load(open('/tmp/w/paint.json'))
json.dump([rows[i] for i in NEW],open('../backups/paintings_before_nsfw_fix.json','w'),ensure_ascii=False,indent=1)
def req(url,data=None,method='GET',hdr=None):
    r=urllib.request.Request(url,data=data,method=method,headers={**H,**(hdr or {})})
    return urllib.request.urlopen(r).read()
for i,(q,o) in NEW.items():
    old=rows[i]; fn=f'/tmp/w/n/{"0v" if i==0 else i}.jpg'
    name=f'r13_{i}.jpg'
    req(f'{BASE}/storage/v1/object/quiz-pics/paintings/{name}',open(fn,'rb').read(),'POST',{'Content-Type':'image/jpeg','x-upsert':'true'})
    url=f'{BASE}/storage/v1/object/public/quiz-pics/paintings/{name}'
    new={'question':q,'option_a':o[0],'option_b':o[1],'option_c':o[2],'option_d':o[3],'correct_answer':'A','image_url':url,'report_count':0}
    f=f"category=eq.{urllib.parse.quote(old['category'])}&image_url=eq.{urllib.parse.quote(old['image_url'],safe='')}"
    res=json.loads(req(f'{BASE}/rest/v1/Fam?{f}',json.dumps(new).encode(),'PATCH',{'Content-Type':'application/json','Prefer':'return=representation'}))
    print(i,len(res))
try: req(f'{BASE}/storage/v1/object/quiz-pics/paintings/_t.txt',method='DELETE')
except Exception as e: print('del',e)
