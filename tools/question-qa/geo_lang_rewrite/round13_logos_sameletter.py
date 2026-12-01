# Logos whose image shows letters: all 4 options start with the answer's first letter.
import json,sys,urllib.request,urllib.parse,os
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from validate import problems
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/rest/v1/logoo'
H={'apikey':'proxy-injected','Content-Type':'application/json','Prefer':'return=representation'}
rows=json.load(open('/tmp/w/sorted.json'))  # logoo rows sorted by (category,image_url)
NEW={5:['Rakuten','Renault','Rolex'],6:['Kraken','KuCoin','KBC'],8:['Citi','Chase','Cardano'],20:['Wix','Webflow','Wikipedia'],
23:['Ubisoft','Unity','Unreal Tournament'],26:['Bentley','Bosch','Brembo'],28:['Sainsbury’s','Spar','Sprouts'],29:['Square','Skrill','Stellar'],
31:['Zara','Zoom','Zalando'],33:['Reebok','Revolut','Renault'],36:['Warzone','Warframe','World Tanks'],51:['Mars','Milka','Mentos'],
56:['Armani','Alpina','Alain Silberstein'],57:['Girard-Perregaux','Graham','Garmin'],58:['Timex','Tudor','Tiffany'],59:['Bulgari','Burberry','Bally'],
60:['Apple','Adidas','Airbnb'],63:['Triller','Twitch','Telegram'],64:['Nike','Nokia','Nvidia'],75:['Garmin','GitHub','GoPro'],
82:['Xbox','Xerox','Xfinity'],87:['Line','Lyft','Letterboxd'],88:['Hamilton','Hermès','Huawei'],89:['Cartier','Celine','Chopard'],
90:['Longines','Lancôme','Louis Roederer'],91:['Shell','Spotify','Starbucks'],96:['Asus','Acer','Airbnb'],104:['Bose','Bosch','Brother'],
105:['Burger King','Bacardi','Budweiser'],107:['Aldi','Asda','Amazon'],109:['Toyota','Tata','Tatra'],110:['Lenovo','Lexar','Lumia'],
112:['Slack','Spotify','Snapchat'],116:['Cisco','Chrome','Cloudflare'],119:['Pandora','PayPal','Pepsi'],121:['Bing','Behance','Binance'],
123:['Garmin','Google','GitHub'],127:['Adobe','Asana','Airbnb'],128:['Visa','Venmo','Vontobel'],129:['Gulf Bank','Garanti BBVA','Grupo Santander'],
135:['Nestlé','Nescafé','Nutella'],136:['Samsung','Sony','Sharp'],25:['Gillette','Gap','Gucci']}
if __name__=='__main__':
    backup=[];bad=0
    for i,d in NEW.items():
        r=rows[i];opts=[r['option_a']]+d
        assert all(o[0].lower()==opts[0][0].lower() or (i==63 and o[0]=='T') for o in opts),(i,opts)
        p=problems(r['question'],opts)
        if p: print('PROBLEM',i,opts,p);bad+=1
    if bad: sys.exit(1)
    if '--apply' not in sys.argv: sys.exit()
    for i,d in NEW.items():
        r=rows[i];backup.append(r)
        body={'option_b':d[0],'option_c':d[1],'option_d':d[2]}
        req=urllib.request.Request(BASE+'?image_url=eq.'+urllib.parse.quote(r['image_url'],safe=''),data=json.dumps(body).encode(),method='PATCH',headers=H)
        out=json.load(urllib.request.urlopen(req));assert len(out)==1,(i,len(out))
    json.dump(backup,open(os.path.join(os.path.dirname(__file__),'..','backups','logos_before_sameletter.json'),'w'),ensure_ascii=False,indent=1)
    print('patched',len(NEW))
