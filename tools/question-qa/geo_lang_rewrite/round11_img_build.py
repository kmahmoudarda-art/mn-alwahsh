import json,random,re
exec(open('lib.py').read())
R=random.Random(2025)
EXTRA={
'car':'Toyota,Nissan,Ford,Mercedes-Benz,BMW,Volkswagen,Kia,Peugeot,Fiat,Volvo,Jaguar,Land Rover,Porsche,Lexus,Jeep,Dodge,Mini,McLaren,Aston Martin,Alfa Romeo,Subaru,Skoda,Genesis,Lotus,Saab,Dacia,Buick,GMC,Lincoln,Ram,Tesla,Ferrari,Maybach,Pagani,Koenigsegg,Mitsubishi',
'sport':'Giro d’Italia,Vuelta a España,Tour of Britain,Super Bowl,Nike,Puma,Asics,Fila,Vans,Converse,Umbro,Lotto,Mizuno,Champion,Spalding,Wilson,NFL,NHL,FIFA,UEFA,La Liga,Bundesliga,Serie A,Lacoste,Quiksilver,Roxy,Oakley,Lululemon,Athleta,Columbia,The North Face,Patagonia,Gymshark',
'hw':'Samsung,Apple,Sony,LG,Asus,Acer,Lenovo,HP,Dell,Nokia,Oppo,Vivo,Xiaomi,Intel,AMD,Logitech,Western Digital,Netgear,D-Link,Cisco,Philips,Panasonic,Siemens,Nvidia,Garmin,GoPro,Fitbit,Beats,Sennheiser,Parrot,Kingston,SanDisk,HyperX,SteelSeries,Gigabyte,Canon,Nikon,Epson,Brother',
'sw':'Windows,macOS,Android,Firefox,Edge,Java,JavaScript,TypeScript,PHP,Ruby,Go,Perl,Docker,GitHub,Slack,Zoom,Skype,Figma,Photoshop,GIMP,Unity,Unreal Engine,WordPress,Shopify,Stripe,Trello,Asana,Evernote,Dropbox,VLC,WinRAR,NordVPN,Mozilla,Opera,Chrome,Safari,Spotify,Python,Node.js,Django,Angular,React,Vue.js,MySQL,SQLite,Redis,Oracle,Linux,Ubuntu,Kali Linux,Heroku,AWS,Azure,Jenkins,Ansible,Terraform',
'social':'Instagram,Snapchat,WhatsApp,Twitter,TikTok,LinkedIn,Pinterest,Reddit,Discord,Skype,Line,KakaoTalk,Clubhouse,BeReal,Bumble,Hinge,Twitch,YouTube,Facebook,Messenger,Telegram,Signal,Viber,WeChat,Tumblr,Quora,Medium,Vimeo,Flickr,Behance,Dribbble,Goodreads,IMDb,Yelp,Foursquare,Triller,Likee,Kuaishou,Weibo',
'media':'Spotify,Netflix,Anghami,Deezer,Napster,Hulu,Disney+,HBO Max,Prime Video,Apple TV,YouTube Music,SoundCloud,Tidal,Pandora,Audible,Shazam,Crunchyroll,Plex,Paramount+,Peacock,Showtime,Starz,BBC,CNN,NBC,CBS,ABC,Fox',
'game':'Metal Gear Solid V,Red Dead Redemption 2,The Legend of Zelda,Grand Theft Auto V,God of War,Red Dead Redemption,Grand Theft Auto,Call of Duty,Halo,Uncharted,Xbox,Nintendo,Steam,Epic Games,EA,Activision,Blizzard,Valve,Capcom,Konami,Bandai Namco,Square Enix,Rockstar,Minecraft,Fortnite,PlayStation,Roblox,Ubisoft,Sega,Riot Games,Unity,Wild Rift,Rocket League,Tekken,Pokémon',
'food':"Burger King,KFC,Pizza Hut,Domino's,Starbucks,Subway,Wendy's,Dunkin',Taco Bell,Papa John's,Chipotle,Talabat,Uber Eats,Careem,Zomato,Grubhub,McDonald's,Pepsi,Coca-Cola,Red Bull,Nespresso,Toblerone,Magnum,Baskin-Robbins,Deliveroo,DoorDash,Gojek,Nestlé,Kellogg's,Lay's,Oreo,Heineken,Monster Energy",
'air':'Emirates,Etihad,Lufthansa,KLM,Delta,United,American Airlines,Saudia,Qatar Airways,Turkish Airlines,Air France,EgyptAir,Booking.com,Airbnb,Skyscanner,Kayak,Agoda,Trip.com,British Airways,Ryanair,Singapore Airlines,Expedia,Tripadvisor,Traveloka,Uber,Lyft,Cathay Pacific,Qantas,Virgin Atlantic,Air Arabia,flydubai,Oman Air',
'travel':'Airbnb,Uber,Lyft,Booking.com,Expedia,Tripadvisor,Skyscanner,Kayak,Agoda,Trip.com,Traveloka,Hotels.com,Trivago,Careem,Grab,Bolt,Hertz,Avis,Marriott,Hilton',
'fin':'Visa,Mastercard,PayPal,Stripe,Revolut,Citi,JPMorgan,HSBC,Santander,Barclays,Binance,Coinbase,Ethereum,Bitcoin,Ripple,Solana,Dogecoin,Litecoin,Tether,Western Union,American Express,Klarna,Robinhood,Wise,Vanguard,Goldman Sachs,Morgan Stanley,BlackRock,Deutsche Bank,UBS,MetaMask,OpenSea',
'retail':'Walmart,Target,Costco,Aldi,Lidl,Tesco,Carrefour,IKEA,Amazon,eBay,Alibaba,Zara,H&M,Unilever,Nestlé,Procter & Gamble,Hermès,Gucci,Prada,Rakuten,Safeway,Kroger,Home Depot,Instacart,Buc-ee’s,Best Buy,Walgreens',
'lux':'Rolex,Omega,Cartier,Chanel,Dior,Gucci,Prada,Hermès,Tiffany & Co.,Louis Vuitton,Swarovski,Hublot,TAG Heuer,IWC,Panerai,Zenith,Longines,Tissot,Breitling,Patek Philippe,Audemars Piguet,Vacheron Constantin,Glashütte,Seiko,Casio,Bulgari,Versace,Fendi,Burberry,Balenciaga',
'toy':'LEGO,Hasbro,Mattel,Playmobil,Fisher-Price,Bandai,Nerf,Hot Wheels,Barbie,Funko,Ravensburger,Nintendo',
'other':'Shell,BP,Total,Dove,Nivea,Colgate,Goodwill,Zillow,Red Cross,WWF,UNICEF,Oral-B,Gillette,Lux,Axe,Pampers,Tide,Ariel,Nestlé,Philips,Safeway,Rightmove,Redfin,Realtor.com'}
POOL={k:[x.strip() for x in v.split(',') if x.strip()] for k,v in EXTRA.items()}
def pool_for(ind,names):
    base=list(dict.fromkeys(POOL.get(ind,[])+names))
    return base
def distract(correct,pool,rng):
    n=len(correct.split())
    key=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
    c=[p for p in pool if key(p)!=key(correct) and key(p) not in key(correct) and key(correct) not in key(p)]
    same=[p for p in c if len(p.split())==n];other=[p for p in c if len(p.split())!=n]
    rng.shuffle(same);rng.shuffle(other)
    return (same+other)[:3]
def tiers(items,n=3):
    # items: list of (…,tier,…) in file order -> equal thirds
    idx=sorted(range(len(items)),key=lambda i:(items[i][-1],i))
    out={}
    per=len(items)/n
    for rank,i in enumerate(idx): out[i]=1 if rank<per else 2 if rank<2*per else 3
    return out
BASE='https://cqqeyvhofbnvjemoihca.supabase.co/storage/v1/object/public/'
def rows_for(cat,items,url,question):
    # items: (key,name,ind,tier)
    names=[x[1] for x in items]
    t=tiers([(x[0],x[1],x[2],int(x[3])) for x in items])
    byind={}
    for x in items: byind.setdefault(x[2],[]).append(x[1])
    L={200:[],400:[],600:[]}
    for i,x in enumerate(items):
        pool=pool_for(x[2],byind[x[2]])
        d=distract(x[1],pool,R)
        L[{1:200,2:400,3:600}[t[i]]].append((x[0],x[1],d))
    out=[]
    for pts,lst in L.items():
        R.shuffle(lst)
        for j,(key,name,d) in enumerate(lst):
            opts=[name]+d
            pr=problems(question,opts)
            out.append({'category':cat,'points':pts,'slot':'A' if j%2==0 else 'B','question':question,'option_a':opts[0],'option_b':opts[1],'option_c':opts[2],'option_d':opts[3],'correct_answer':'A','used':False,'image_url':url(key),'report_count':0,'_pr':pr})
    return out
if __name__=='__main__':
    logos=[l.strip().split('|') for l in open('logos_data.txt') if l.strip()]
    brands=[l.strip().split('|') for l in open('brands_data.txt') if l.strip()]
    LR=rows_for('Logos',[(p[0],p[1],p[2],p[3]) for p in logos],lambda k:f'{BASE}logoo/v2/{k}.png','ما هذا اللجو ؟')
    BR=rows_for('براندات',[(p[0],p[1],p[2],p[3]) for p in brands],lambda k:f'{BASE}brands/{k}.png','ما هي هذه العلامة التجارية؟')
    from collections import Counter
    for nm,rr in (('Logos',LR),('براندات',BR)):
        print(nm,len(rr),Counter(r['points'] for r in rr),'problem rows',sum(1 for r in rr if r['_pr']))
        for r in rr:
            if r['_pr']: print('  ',r['option_a'],[r['option_b'],r['option_c'],r['option_d']],r['_pr'][0][:40])
    json.dump({'Logos':LR,'براندات':BR},open('img_rows.json','w'),ensure_ascii=False)
