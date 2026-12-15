# -*- coding: utf-8 -*-
"""Mini-Display – Wochen-Briefing (Dashboard-Look) fuer Kindle PW2 (758x1024, Graustufen).
Datenquellen produktiv: iCloud-ICS (Termine) + Open-Meteo (Wetter Ulm, ohne API-Key)."""
import os, datetime as dt
from PIL import Image, ImageDraw, ImageFont
import icalendar, recurring_ical_events

W,H=758,1024; SS=3; MW,MH=W*SS,H*SS
INTER=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts")+os.sep
DEJA=INTER+"Inter-Regular.otf"
def ff(wt,px):
    p=INTER+f"Inter-{wt}.otf"
    if os.path.exists(p): return ImageFont.truetype(p,int(px*SS))
    return ImageFont.truetype(DEJA,int(px*SS))
INK,INK2,FAINT,HAIR,BORDER,CARD,TODAY=25,85,140,205,203,248,236
WD=["Mo","Di","Mi","Do","Fr","Sa","So"]; MON=["Jan","Feb","Mär","Apr","Mai","Jun","Jul","Aug","Sep","Okt","Nov","Dez"]
MONL=["Januar","Februar","März","April","Mai","Juni","Juli","August","September","Oktober","November","Dezember"]
def tp(t): return f"{t}°".replace("-","−")

# ---- Beispiel-Termine (produktiv: iCloud-Feeds) ----
def ics(name,events):
    c=icalendar.Calendar(); c.add('prodid','-//d//'); c.add('version','2.0'); c.add('x-wr-calname',name)
    for ev in events:
        e=icalendar.Event(); e.add('summary',ev['s'])
        if ev.get('allday'): e.add('dtstart',ev['d']); e.add('dtend',ev['d']+dt.timedelta(days=ev.get('days',1)))
        else: e.add('dtstart',ev['d']); e.add('dtend',ev['d']+dt.timedelta(hours=1))
        c.add_component(e)
    return c.to_ical()
Y=2026
privat=ics("Privat",[{'s':"Zahnarzt Dr. Berg",'d':dt.datetime(Y,12,12,10,0)},{'s':"Abendessen mit Viola",'d':dt.datetime(Y,12,12,19,30)},
 {'s':"Brunch bei den Eltern",'d':dt.datetime(Y,12,13,11,0)},{'s':"Athletiktraining",'d':dt.datetime(Y,12,16,18,30)},{'s':"Padel mit Michi",'d':dt.datetime(Y,12,18,17,0)}])
gesch=ics("Geschäftlich",[{'s':"Dienstreise Freiburg",'d':dt.date(Y,12,14),'allday':True,'days':2},{'s':"Team-Call",'d':dt.datetime(Y,12,14,9,0)},
 {'s':"Kundentermin Holcim",'d':dt.datetime(Y,12,15,14,0)},{'s':"Angebot BUZZI",'d':dt.datetime(Y,12,17,8,10)}])
FEEDS=[("Privat",privat),("Geschäftlich",gesch)]
# ---- Beispiel-Wetter (produktiv: Open-Meteo, Ulm 48.40/9.99) ----
WEATHER={'now':{'temp':-3,'feels':-6,'cond':'Reifnebel','icon':'fog'},
         'days':[('So',0,-2,'cloud'),('Mo',-1,-3,'snow'),('Di',2,0,'rain')]}
# ---- Beispiel-Einkaufsliste (produktiv: geteilte iCloud-Erinnerungen o. Bring!) ----
SHOPPING=["Milch","Katzenfutter","Brot","Kaffeebohnen","Spülmaschinentabs","Bananen"]

# ================= Produktiv-Datenquellen =================
import urllib.request as _url, urllib.parse as _up, json as _json
def _get(u,headers=None,data=None,timeout=30):
    with _url.urlopen(_url.Request(u,data=data,headers=headers or {}),timeout=timeout) as r: return r.read()
def fetch_ics(u): return _get(u.replace("webcal://","https://"),headers={"User-Agent":"mini-display/1.0"})
def get_feeds():
    feeds=[]
    for label,env in (("Privat","CAL_PRIVAT"),("Geschäftlich","CAL_GESCH")):
        u=os.environ.get(env,"").strip()
        if not u: continue
        try: feeds.append((label,fetch_ics(u)))
        except Exception as e: print("ICS-Fehler",label,e)
    return feeds
_WICON={0:"sun",1:"sun",2:"cloud",3:"cloud",45:"fog",48:"fog",51:"rain",53:"rain",55:"rain",56:"rain",57:"rain",
 61:"rain",63:"rain",65:"rain",66:"rain",67:"rain",71:"snow",73:"snow",75:"snow",77:"snow",80:"rain",81:"rain",
 82:"rain",85:"snow",86:"snow",95:"rain",96:"rain",99:"rain"}
_WTXT={0:"Klar",1:"Heiter",2:"Wolkig",3:"Bedeckt",45:"Nebel",48:"Reifnebel",51:"Niesel",53:"Niesel",55:"Niesel",
 56:"Gefr. Niesel",57:"Gefr. Niesel",61:"Regen",63:"Regen",65:"Starkregen",66:"Gefr. Regen",67:"Gefr. Regen",
 71:"Schnee",73:"Schnee",75:"Viel Schnee",77:"Schneegriesel",80:"Schauer",81:"Schauer",82:"Starke Schauer",
 85:"Schneeschauer",86:"Schneeschauer",95:"Gewitter",96:"Gewitter",99:"Gewitter"}
def get_weather(lat=48.3984,lon=9.9916):
    try:
        u=(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
           "&current=temperature_2m,apparent_temperature,weather_code"
           "&daily=weather_code,temperature_2m_max,temperature_2m_min&timezone=Europe%2FBerlin&forecast_days=4")
        j=_json.loads(_get(u)); c=j["current"]; dl=j["daily"]; wd=["Mo","Di","Mi","Do","Fr","Sa","So"]; days=[]
        for i in range(1,4):
            d0=dt.date.fromisoformat(dl["time"][i])
            days.append((wd[d0.weekday()],round(dl["temperature_2m_max"][i]),round(dl["temperature_2m_min"][i]),
                         _WICON.get(dl["weather_code"][i],"cloud")))
        code=c["weather_code"]
        return {"now":{"temp":round(c["temperature_2m"]),"feels":round(c["apparent_temperature"]),
                "cond":_WTXT.get(code,"—"),"icon":_WICON.get(code,"cloud")},"days":days}
    except Exception as e: print("Wetter-Fehler",e); return None
_BK="cof4Nc6D8saplXjE3h3HXqHH8m7VU2i1Gs0g85Sp"
def get_shopping():
    email=os.environ.get("BRING_EMAIL","").strip(); pw=os.environ.get("BRING_PASSWORD","").strip()
    if not email or not pw: return None
    try:
        a=_json.loads(_get("https://api.getbring.com/rest/v2/bringauth",
            data=_up.urlencode({"email":email,"password":pw}).encode(),
            headers={"Content-Type":"application/x-www-form-urlencoded"}))
        H={"Authorization":f'Bearer {a["access_token"]}',"X-BRING-API-KEY":_BK,
           "X-BRING-CLIENT":"webApp","X-BRING-CLIENT-SOURCE":"webApp","X-BRING-COUNTRY":"DE"}
        luid=a.get("bringListUUID"); want=os.environ.get("BRING_LIST","").strip().lower()
        if want:
            for l in _json.loads(_get(f'https://api.getbring.com/rest/bringusers/{a["uuid"]}/lists',headers=H)).get("lists",[]):
                if l.get("name","").lower()==want: luid=l.get("listUuid"); break
        it=_json.loads(_get(f"https://api.getbring.com/rest/v2/bringlists/{luid}",headers=H))
        return [f'{x["name"]} ({x["specification"]})' if x.get("specification") else x["name"] for x in it.get("purchase",[])]
    except Exception as e: print("Bring!-Fehler",e); return []

try:
    from zoneinfo import ZoneInfo as _ZI; _TZ=_ZI("Europe/Berlin")
except Exception: _TZ=None
def _naive_local(x):
    if isinstance(x,dt.datetime) and x.tzinfo is not None:
        if _TZ is not None: x=x.astimezone(_TZ)
        return x.replace(tzinfo=None)
    return x
def collect(feeds,start,days):
    sd=start.date() if isinstance(start,dt.datetime) else start
    ed=sd+dt.timedelta(days=days); out=[]
    for label,raw in feeds:
        try:
            cal=icalendar.Calendar.from_ical(raw)
            for comp in recurring_ical_events.of(cal).between(sd,ed):
                s=comp.get('dtstart').dt
                if isinstance(s,dt.datetime):
                    s=_naive_local(s); day,allday,t=s.date(),False,s.strftime("%H:%M")
                else:
                    day,allday,t=s,True,None
                out.append(dict(day=day,allday=allday,time=t,title=str(comp.get('summary')),start=s))
        except Exception as e:
            print("Kalender-Parsefehler",label,e)
    seen=set(); uniq=[]
    for e in out:
        k=(e['day'],e['allday'],e['time'],e['title'])
        if k in seen: continue
        seen.add(k); uniq.append(e)
    return uniq

def card(d,b,r=16,fill=CARD,outline=BORDER,w=2): d.rounded_rectangle(list(b),radius=r*SS,fill=fill,outline=outline,width=w*SS)
def brackets(d,b,ln=11,ins=10,fill=INK2,w=2):
    x0,y0,x1,y1=b; ln*=SS; ins*=SS; w*=SS
    for cx,cy,dx,dy in [(x0+ins,y0+ins,1,1),(x1-ins,y0+ins,-1,1),(x0+ins,y1-ins,1,-1),(x1-ins,y1-ins,-1,-1)]:
        d.line([(cx,cy),(cx+dx*ln,cy)],fill=fill,width=w); d.line([(cx,cy),(cx,cy+dy*ln)],fill=fill,width=w)
def trunc(d,s,font,mw):
    if d.textlength(s,font=font)<=mw: return s
    while s and d.textlength(s+"…",font=font)>mw: s=s[:-1]
    return s+"…"
def ctext(d,cx,cy,s,font,fill): d.text((cx-d.textlength(s,font=font)/2,cy),s,font=font,fill=fill)

def wicon(d,cx,cy,s,kind):
    s*=SS; lw=2*SS
    def cloud(ox,oy,sc=1.0):
        rr=s*0.30*sc
        d.ellipse([ox-rr*1.6,oy-rr*0.2,ox-rr*0.2,oy+rr*1.2],outline=INK,width=lw)
        d.ellipse([ox-rr*0.9,oy-rr,ox+rr*0.9,oy+rr*0.9],outline=INK,width=lw)
        d.ellipse([ox+rr*0.1,oy-rr*0.2,ox+rr*1.6,oy+rr*1.2],outline=INK,width=lw)
        d.rectangle([ox-rr*1.5,oy+rr*0.5,ox+rr*1.5,oy+rr*1.2],fill=255)
        d.line([(ox-rr*1.4,oy+rr*1.15),(ox+rr*1.5,oy+rr*1.15)],fill=INK,width=lw)
    if kind=="sun":
        r=s*0.28
        for a in range(8):
            import math; ang=a*math.pi/4
            d.line([(cx+math.cos(ang)*r*1.4,cy+math.sin(ang)*r*1.4),(cx+math.cos(ang)*r*1.9,cy+math.sin(ang)*r*1.9)],fill=INK,width=lw)
        d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=INK,width=lw)
    elif kind=="cloud": cloud(cx,cy)
    elif kind=="rain":
        cloud(cx,cy-s*0.12)
        for i in (-1,0,1): d.line([(cx+i*s*0.28,cy+s*0.42),(cx+i*s*0.28-s*0.1,cy+s*0.66)],fill=INK,width=lw)
    elif kind=="snow":
        cloud(cx,cy-s*0.12)
        for i in (-1,0,1): d.text((cx+i*s*0.26-4*SS,cy+s*0.36),"∗",font=ff("Bold",12),fill=INK)
    elif kind=="fog":
        for k,yy in enumerate([-0.25,0.0,0.25,0.5]):
            d.line([(cx-s*0.5,cy+s*yy),(cx+s*0.5,cy+s*yy)],fill=INK if k%2==0 else INK2,width=lw)

def render(feeds,weather,out="briefing.png",now=None):
    now=now or dt.datetime.now(); today=now.date()
    evs=collect(feeds,dt.datetime.combine(today,dt.time()),7)
    sdt=lambda e:(e['start'] if isinstance(e['start'],dt.datetime) else dt.datetime.combine(e['start'],dt.time()))
    up=sorted([e for e in evs if sdt(e)>=now],key=sdt); nxt=up[0] if up else None
    cnt_t=len([e for e in evs if e['day']==today]); cnt_w=len(evs)
    img=Image.new("L",(MW,MH),255); d=ImageDraw.Draw(img); M=22*SS; G=14*SS

    # Kopf (kompakt)
    d.text((M,22*SS),f"{WD[today.weekday()]}, {today.day}. {MON[today.month-1]}.",font=ff("Bold",27),fill=INK)
    d.text((MW-M,8*SS),f"{now:%H:%M}",font=ff("Light",40),fill=INK,anchor="ra")
    d.text((MW-M,52*SS),f"aktualisiert · KW {today.isocalendar()[1]}",font=ff("Regular",12),fill=FAINT,anchor="ra")

    # KPI (kleiner)
    ky0,kh=82*SS,96*SS; tw=(MW-2*M-2*G)/3
    tiles=[("HEUTE",str(cnt_t),"Termine"),
           ("NÄCHSTER",(nxt['time'] if (nxt and not nxt['allday']) else("ganztg." if nxt else "—")),
            (f"{WD[nxt['day'].weekday()]} · {trunc(d,nxt['title'],ff('Regular',12),tw-24*SS)}" if nxt else "nichts geplant")),
           ("DIESE WOCHE",str(cnt_w),"Termine")]
    for i,(lab,big,sub) in enumerate(tiles):
        x0=M+i*(tw+G); b=(x0,ky0,x0+tw,ky0+kh); card(d,b); brackets(d,b)
        d.text((x0+14*SS,ky0+11*SS),lab,font=ff("SemiBold",11),fill=INK2)
        bf=ff("Thin",38) if len(big)<=3 else ff("Thin",30)
        ctext(d,x0+tw/2,ky0+kh/2-26*SS,big,bf,INK)
        ctext(d,x0+tw/2,ky0+kh-24*SS,sub,ff("Regular",12),FAINT)

    # Wochen-Karte (groesser)
    wy0=ky0+kh+G; pad=20*SS; hdr=46*SS; rh=55*SS; wy1=wy0+hdr+7*rh+8*SS; b=(M,wy0,MW-M,wy1); card(d,b)
    d.text((M+pad,wy0+13*SS),"WOCHE",font=ff("SemiBold",13),fill=INK2)
    d.text((MW-M-pad,wy0+13*SS),"7 TAGE",font=ff("SemiBold",12),fill=FAINT,anchor="ra")
    d.line([(M+pad,wy0+42*SS),(MW-M-pad,wy0+42*SS)],fill=HAIR,width=1*SS)
    r0=wy0+hdr; tcol=M+pad+150*SS; ttl=tcol+95*SS
    for i in range(7):
        day=today+dt.timedelta(days=i); ry=r0+i*rh; is_t=(i==0)
        de=sorted([e for e in evs if e['day']==day],key=lambda e:(e['time'] is not None,e['time'] or ""))
        if is_t: d.rounded_rectangle([M+pad-8*SS,ry+3*SS,MW-M-pad+8*SS,ry+rh-4*SS],radius=9*SS,fill=TODAY)
        col=INK if day.weekday()<5 else FAINT
        d.text((M+pad,ry+rh/2-18*SS),WD[day.weekday()],font=ff("SemiBold",19),fill=INK if is_t else col)
        d.text((M+pad,ry+rh/2+4*SS),f"{day.day:02d}.{day.month:02d}.",font=ff("Regular",14),fill=INK2 if is_t else FAINT)
        shown=de[:2]
        if not shown: d.text((tcol,ry+rh/2-11*SS),"—",font=ff("Regular",16),fill=HAIR)
        else:
            n=len(shown); lh=23*SS; y=ry+rh/2-(n*lh)/2
            for e in shown:
                if e['allday']:
                    d.text((tcol,y),"ganztg.",font=ff("Regular",14),fill=FAINT)
                    d.text((ttl,y),trunc(d,e['title'],ff("Regular",16),(MW-M-pad)-ttl-6*SS),font=ff("Regular",16),fill=INK)
                else:
                    d.text((tcol,y),e['time'],font=ff("SemiBold",16),fill=INK)
                    d.text((ttl,y),trunc(d,e['title'],ff("Regular",16),(MW-M-pad)-ttl-6*SS),font=ff("Regular",16),fill=INK2)
                y+=lh
            if len(de)>2: d.text((ttl,y),f"+{len(de)-2} weitere",font=ff("Regular",13),fill=FAINT)
        if i<6: d.line([(M+pad,ry+rh),(MW-M-pad,ry+rh)],fill=238,width=1*SS)

    # Unten: Einkaufsliste | Wetter | Monat
    by0=wy1+G; by1=MH-18*SS; bh=by1-by0
    tot=MW-2*M-2*G; w_e=tot*0.40; w_w=tot*0.29; w_m=tot*0.31
    xe=M; xw=xe+w_e+G; xm=xw+w_w+G
    for x,w in ((xe,w_e),(xw,w_w),(xm,w_m)): card(d,(x,by0,x+w,by1))
    # Einkaufsliste
    pe=18*SS
    d.text((xe+pe,by0+16*SS),"EINKAUFSLISTE",font=ff("SemiBold",13),fill=INK2)
    d.text((xe+w_e-pe,by0+16*SS),str(len(SHOPPING)),font=ff("SemiBold",13),fill=FAINT,anchor="ra")
    d.line([(xe+pe,by0+48*SS),(xe+w_e-pe,by0+48*SS)],fill=HAIR,width=1*SS)
    yy=by0+64*SS; lh=34*SS
    for it in SHOPPING[:8]:
        d.rounded_rectangle([xe+pe,yy+1*SS,xe+pe+17*SS,yy+18*SS],radius=3*SS,outline=INK2,width=2*SS)
        d.text((xe+pe+28*SS,yy),trunc(d,it,ff("Regular",15),w_e-2*pe-28*SS),font=ff("Regular",15),fill=INK)
        yy+=lh
    if len(SHOPPING)>8: d.text((xe+pe,yy),f"+{len(SHOPPING)-8} weitere",font=ff("Regular",12),fill=FAINT)
    # Wetter (kompakt)
    pw=16*SS; noww=weather['now']
    d.text((xw+pw,by0+16*SS),"WETTER · ULM",font=ff("SemiBold",12),fill=INK2)
    d.line([(xw+pw,by0+48*SS),(xw+w_w-pw,by0+48*SS)],fill=HAIR,width=1*SS)
    d.text((xw+pw,by0+0.30*bh),tp(noww['temp']),font=ff("Thin",48),fill=INK)
    wicon(d,xw+w_w-pw-22*SS,by0+0.36*bh,28,noww['icon'])
    d.text((xw+pw,by0+0.60*bh),noww['cond'],font=ff("SemiBold",14),fill=INK)
    d.text((xw+pw,by0+0.71*bh),f"gefühlt {tp(noww['feels'])}",font=ff("Regular",12),fill=FAINT)
    d.line([(xw+pw,by0+0.80*bh),(xw+w_w-pw,by0+0.80*bh)],fill=HAIR,width=1*SS)
    fc=" · ".join(f"{wd} {tp(hi)}" for wd,hi,lo,ic in weather['days'])
    d.text((xw+pw,by0+0.85*bh),fc,font=ff("Regular",12),fill=INK2)
    # Monat
    d.text((xm+16*SS,by0+16*SS),MONL[today.month-1].upper(),font=ff("SemiBold",12),fill=INK2)
    import calendar as _cal
    cal_w=w_m-32*SS; cell=cal_w/7; gx=xm+16*SS; gy=by0+50*SS
    for j,wl in enumerate(["M","D","M","D","F","S","S"]): ctext(d,gx+cell*j+cell/2,gy,wl,ff("SemiBold",10),FAINT)
    gy+=22*SS; weeks=_cal.Calendar(firstweekday=0).monthdayscalendar(today.year,today.month)
    step=(by1-14*SS-gy)/len(weeks); rr=min(cell,step)*0.44
    for r,wk in enumerate(weeks):
        for j,dn in enumerate(wk):
            if dn==0: continue
            cxp=gx+cell*j+cell/2; cyp=gy+r*step+step/2
            if dn==today.day:
                d.ellipse([cxp-rr,cyp-rr,cxp+rr,cyp+rr],fill=INK)
                d.text((cxp,cyp),str(dn),font=ff("SemiBold",12),fill=255,anchor="mm")
            else:
                d.text((cxp,cyp),str(dn),font=ff("Regular",12),fill=INK2 if j<5 else FAINT,anchor="mm")

    img=img.resize((W,H),Image.LANCZOS); img.save(out); print("ok",out)

if __name__=="__main__":
    try:
        from zoneinfo import ZoneInfo
        now=dt.datetime.now(ZoneInfo("Europe/Berlin")).replace(tzinfo=None)
    except Exception:
        now=dt.datetime.now()
    feeds=get_feeds() or FEEDS
    weather=get_weather() or WEATHER
    sh=get_shopping()
    if sh is not None: SHOPPING=sh
    render(feeds,weather,"briefing.png",now=now)
    print("fertig – briefing.png")
