# Brands image questions: all four options start with the same letter as the answer.
import json,sys,urllib.request,urllib.parse
sys.path.insert(0,'..')
from validate import problems
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/rest/v1/logoo'
H={'apikey':'proxy-injected','Content-Type':'application/json','Prefer':'return=representation'}
D={'Acura':'Audi,Alpina,Abarth','Angular':'Apache,Ansible,Atom','Bitcoin':'Binance,Bybit,Bitfinex','Bugatti':'Bentley,BMW,Buick',
'Dogecoin':'Dash,Decred,Dai','Facebook':'Fiverr,Flickr,Foursquare','Fedora':'Firefox,Figma,Fastly','Gmail':'GitHub,GitLab,Grammarly',
'Goodreads':'Glassdoor,Giphy,Gumroad','Honda':'Hyundai,Holden,Hummer','Hyundai':'Honda,Hino,Haval','Kick':'Kik,Klarna,Kayak',
'Kotlin':'Kubernetes,Kafka,Kibana','Laravel':'Linux,Lodash,Lua','Litecoin':'Lisk,Loopring,Livepeer','Mastodon':'Medium,Messenger,Meetup',
"McDonald's":'Maggi,Mars,Magnum','Motorola':'Microsoft,Micron,Marshall','Netlify':'Netflix,Nextcloud,Nuxt','New Balance':'North Face,Nike,NFL',
'NGINX':'Node.js,npm,Nagios','Notion':'Netflix,Nextdoor,Nest','OnePlus':'Oppo,Oracle,Orange','Pandora':'Pinterest,Peloton,Patreon',
'QuickTime':'Quora,Qualcomm,QuickBooks','Quora':'Qualcomm,Qantas,QuickTime','Rolls-Royce':'Renault,Rivian,Ram','Rust':'Ruby,Redis,React',
'Seagate':'Samsung,SanDisk,Sennheiser','SEAT':'Skoda,Suzuki,Subaru','Sega':'Sony,Supercell,Sharp','Smart':'Skoda,Subaru,Suzuki',
'Suzuki':'Subaru,Seat,Skoda','Tata':'Toyota,Tesla,Triumph','Tether':'Tron,Terra,Tezos','Threads':'Twitter,Tumblr,Telegram',
'Tumblr':'Twitch,Twitter,Telegram','Ubiquiti':'Uber,Udemy,Unity','Unilever':'Uber,Unity,Ubisoft','Vimeo':'Viber,Vine,Vevo',
'Vivaldi':'Vercel,Vue.js,Visa','Vue.js':'Vite,Vercel,Vim','Webex':'WhatsApp,WeChat,Weibo','Western Union':'Wells Fargo,Wise,WorldRemit',
'Wikipedia':'WordPress,Wix,WhatsApp'}
def get(q): return json.load(urllib.request.urlopen(urllib.request.Request(BASE+'?'+q,headers=H)))
rows=[r for r in get('select=*&category=eq.'+urllib.parse.quote('براندات')+'&limit=500') if r['option_a'] in D]
json.dump(rows,open('../backups/brands_before_sameletter.json','w'),ensure_ascii=False,indent=1)
for r in rows:
    d=D[r['option_a']].split(',');opts=[r['option_a']]+d
    assert len({o[0].lower() for o in opts})==1,opts
    pr=problems(r['question'],opts)
    if pr: print('SKIP',opts,pr);continue
    new={'option_b':d[0],'option_c':d[1],'option_d':d[2]}
    req=urllib.request.Request(BASE+'?image_url=eq.'+urllib.parse.quote(r['image_url'],safe=''),data=json.dumps(new).encode(),method='PATCH',headers=H)
    urllib.request.urlopen(req).read()
print('patched',len(rows))
