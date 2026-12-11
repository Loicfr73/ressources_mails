"""Coach Trail – mail « Lac du Bourget · Balises ».
Usage : python3 -I mail_trail.py params.json SORTIE_DIR [--sans-apercu]
Produit dans SORTIE_DIR : mail.html, img/*.png, attachments.json (pièces jointes intégrées, dans l'ordre cid:attN)
et apercu.png (sauf avec --sans-apercu).
params.json : voir EXEMPLE en bas du fichier (python3 -I mail_trail.py --exemple). Les CSV de sortie (format HealthFit/WorkOutDoors)
servent au profil coloré par la FC.
v2 (05/12/2026, validée par Loïc) : ligne « À quoi ça sert » sous chaque rubrique ; couleurs de fond en bgcolor + background-color
(Gmail supprime la propriété « background: ») ; liste « Nouveaux fichiers HealthFit » déplacée en bas du mail.
v3 (11/12/2026) : rangé dans le dépôt public Loicfr73/ressources_mails. Les polices Barlow (polices/) et les 5 images fixes
(trail/ : bandeau, balise tenue, balise à revoir, prochaine balise, repère de titre) sont téléchargées depuis le dépôt :
plus d'installation npm, et seuls les graphiques de la sortie sont dessinés. Secours : npm et dessin local si le dépôt ne répond pas.
"""
import sys,os,json,base64,hashlib,subprocess,datetime as dt,pathlib
DEPOT='https://raw.githubusercontent.com/Loicfr73/ressources_mails/main/'
EXEMPLE='''{"aujourdhui":"2026-12-04","surtitre":"Vendredi 4 décembre · 12 h 07",
 "titre1":"Belle retenue,","titre2":"un cran trop haut.","alerte":"",
 "fichiers":[{"titre":"2026-12-04-082537-Course à pied (plein air)-WorkOutDoors.csv","dossier":"HealthFit","date":"04/12 09:14","taille":"390 Ko","statut":"traité","ok":true}],
 "fichiers_note":"Recherche dans le dossier HealthFit depuis le 04/12 12:08.",
 "sorties":[{"libelle":"Course · 04/12 à 8 h 25 · récupération","csv":"/chemin/sortie.csv","zones":[67,23,10],
   "stats":{"duree":"44","dist":"5,4","dplus":"158","fc":"134","fcmax":"154"},"dix":[121,142,128,132,141,140,147,145,144,144],
   "balises":[{"ok":false,"titre":"Récupération sous 130","detail":"134 de moyenne"},{"ok":true,"titre":"Départ sous 138","detail":"133 sur 5 min"}],
   "bon_point":"…","a_corriger":"…"}],
 "recup":{"date":"3 décembre","pouls":"52","vfc":"98","sommeil":"7,1","ref_pouls":"▼ réf. 56 · bien","ref_vfc":"▲ réf. 81","ref_sommeil":"= réf. 7,1 h",
   "series":{"pouls":[51,53,71,59,53,55,52],"vfc":[96,84,121,74,116,111,98],"sommeil":[7.7,6.5,8.0,7.4,7.7,7.8,7.1]}},
 "propositions":"","suite":{"titre":"Lundi 7 · Facile 45 min","defi":"Marcher dans la côte dès 138."},
 "maj":"Mises à jour : journal Drive oui · tableau de bord oui · plan oui."}'''
if len(sys.argv)>1 and sys.argv[1]=='--exemple': print(EXEMPLE);sys.exit(0)
import numpy as np,pandas as pd
P=json.load(open(sys.argv[1]));OUT=pathlib.Path(sys.argv[2]);(OUT/'img').mkdir(parents=True,exist_ok=True)
APERCU='--sans-apercu' not in sys.argv
def curl(url,dest):
    try: subprocess.run(['curl','-sfL',url,'-o',str(dest)],check=True,timeout=60);return dest.exists() and dest.stat().st_size>0
    except Exception: return False
# ---------- polices (dépôt, sinon npm)
FONTS={('BC',700,'normal'):'barlow-condensed-latin-700-normal.woff2',('BC',800,'normal'):'barlow-condensed-latin-800-normal.woff2',
       ('B',400,'normal'):'barlow-latin-400-normal.woff2',('B',600,'normal'):'barlow-latin-600-normal.woff2'}
FD=OUT/'fonts';FD.mkdir(exist_ok=True)
if not all(curl(DEPOT+'polices/'+f,FD/f) for f in FONTS.values()):
    subprocess.run(['npm','i','--silent','--prefix',str(FD),'@fontsource/barlow','@fontsource/barlow-condensed'],check=True)
    for f in FONTS.values():
        pkg='barlow-condensed' if f.startswith('barlow-condensed') else 'barlow'
        (FD/f).write_bytes((FD/f'node_modules/@fontsource/{pkg}/files/{f}').read_bytes())
CSS=''.join(f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:{st};src:url(data:font/woff2;base64,{base64.b64encode((FD/f).read_bytes()).decode()})}}" for (fam,w,st),f in FONTS.items())
AB,LAC,LACF,LAG,SUN,COR,CORF,SAB,ECU,INK,MUT='#062A36','#00877F','#0A6E67','#2ED9C3','#FFD23F','#FF5A5F','#C2363B','#FFF7E8','#F1FBF9','#0B2B36','#557079'
def zc(h): return LAC if h<=138 else (SUN if h<=145 else COR)
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;')
# ---------- images (SVG -> PNG)
SVG={}
def hero(W=600,H=300):
    pts=[(0,.80),(.18,.74),(.34,.70),(.46,.63),(.55,.58),(.60,.47),(.625,.40),(.645,.47),(.66,.55),(.72,.66),(.82,.71),(1,.74)]
    r=' L'.join(f'{x*W:.0f} {y*H:.0f}' for x,y in pts)
    s=f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs><linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0A4D5C"/><stop offset=".62" stop-color="#0E8C86"/><stop offset="1" stop-color="#5FD9C4"/></linearGradient><radialGradient id="s" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{SUN}"/><stop offset=".55" stop-color="#FFB347"/><stop offset="1" stop-color="{COR}" stop-opacity="0"/></radialGradient><linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LAG}"/><stop offset="1" stop-color="{AB}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#k)"/><circle cx="{W*.70}" cy="{H*.66}" r="78" fill="url(#s)"/><path d="M{r} V{H} H0Z" fill="{AB}"/><path d="M{r}" fill="none" stroke="{SUN}" stroke-width="1.6"/><rect y="{H*.82}" width="{W}" height="{H*.18}" fill="url(#l)"/>'
    for i,(y,o) in enumerate([(.855,.55),(.89,.4),(.925,.3),(.96,.2)]): s+=f'<path d="M{W*.55} {H*y}h{W*(.22-.04*i)}" stroke="{SUN}" stroke-width="2.5" stroke-linecap="round" opacity="{o}"/>'
    for y in (.87,.91,.95): s+=f'<path d="M0 {H*y} q{W/12} -5 {W/6} 0'+f' t{W/6} 0'*5+'" fill="none" stroke="#fff" stroke-opacity=".15"/>'
    return s+'</svg>'
def blaze(kind,w=30):
    h=round(w*.7)
    if kind=='ok': i=f'<rect x="3" y="4" width="{w-6}" height="{h/2-5}" rx="1.5" fill="{LAG}"/><rect x="3" y="{h/2+1}" width="{w-6}" height="{h/2-5}" rx="1.5" fill="{LAC}"/>'
    elif kind=='ko': i=f'<path d="M5 4L{w-5} {h-4}M{w-5} 4L5 {h-4}" stroke="{COR}" stroke-width="4.5" stroke-linecap="round"/>'
    else: i=f'<path d="M5 {h/2+3}H{w-9}V5" fill="none" stroke="{SUN}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" rx="4" fill="#fff" stroke="{AB}" stroke-opacity=".18"/>{i}</svg>'
def mini(): return f'<svg width="22" height="14"><rect width="22" height="5.5" rx="1.5" fill="{LAG}"/><rect y="8.5" width="22" height="5.5" rx="1.5" fill="{LAC}"/></svg>'
def spark(v,w=150,h=40):
    v=np.array(v,float);lo,hi=np.nanmin(v),np.nanmax(v);X=lambda i:4+i*(w-8)/max(1,len(v)-1);Y=lambda x:h-5-(x-lo)/(hi-lo+1e-9)*(h-10)
    p=' '.join(f'{X(i):.1f},{Y(x):.1f}' for i,x in enumerate(v) if not np.isnan(x))
    return f'<svg width="{w}" height="{h}"><polyline points="{p}" fill="none" stroke="{LAC}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{X(len(v)-1):.1f}" cy="{Y(v[-1]):.1f}" r="4" fill="{LAC}" stroke="#fff" stroke-width="1.5"/></svg>'
def profile(csv,W=552,H=170):
    d=pd.read_csv(csv,sep=';',decimal=',');d.columns=[c.strip() for c in d.columns];d=d.sort_values('Since start (second)')
    d['alt']=d['Elevation (meter)'].interpolate().bfill().rolling(15,center=True,min_periods=1).mean();d['hr']=d['Heart Rate (bpm)'].interpolate().bfill()
    d['km']=d['Distance (meter)'].ffill().fillna(0)/1000
    g=d.groupby((d.km*40).round()).agg(km=('km','mean'),alt=('alt','mean'),hr=('hr','mean')).reset_index(drop=True)
    x0,x1,y0,y1=6,W-6,18,H-22;amin,amax=g.alt.min()-8,g.alt.max()+8;km=max(g.km.max(),.1)
    X=lambda k:x0+(k/km)*(x1-x0);Y=lambda a:y1-(a-amin)/(amax-amin)*(y1-y0)
    s=f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    for i in range(len(g)-1):
        a,b=g.iloc[i],g.iloc[i+1];c=zc(a.hr)
        s+=f'<path d="M{X(a.km):.1f} {Y(a.alt):.1f}L{X(b.km):.1f} {Y(b.alt):.1f}L{X(b.km):.1f} {y1}L{X(a.km):.1f} {y1}Z" fill="{c}" fill-opacity=".9" stroke="{c}" stroke-width=".6"/>'
    s+=f'<polyline points="{" ".join(f"{X(r.km):.1f},{Y(r.alt):.1f}" for r in g.itertuples())}" fill="none" stroke="{AB}" stroke-width="2" stroke-linejoin="round"/>'
    r=g.loc[g.alt.idxmax()];s+=f'<text x="{X(r.km):.0f}" y="{Y(r.alt)-6:.0f}" text-anchor="middle" font-family="BC" font-weight="700" font-size="13" fill="{INK}">{r.alt:.0f} m</text>'
    step=1 if km<=12 else (5 if km<=60 else 10)
    for k in range(0,int(km)+1,step): s+=f'<text x="{X(k):.0f}" y="{H-6}" text-anchor="middle" font-family="B" font-size="11" fill="{MUT}">{k} km</text>'
    return s+'</svg>'
def dix(vals,W=552,H=170):
    n=len(vals);bw=(W-20)/n;sc=3.2;base=110
    s=f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
    for i,v in enumerate(vals):
        hh=max(4,(v-base)*sc);x=10+i*bw
        s+=f'<rect x="{x+5:.1f}" y="{H-24-hh:.1f}" width="{bw-10:.1f}" height="{hh:.1f}" rx="8" fill="{zc(v)}"/><text x="{x+bw/2:.1f}" y="{H-30-hh:.1f}" text-anchor="middle" font-family="BC" font-weight="700" font-size="14" fill="{INK}">{v:.0f}</text><text x="{x+bw/2:.1f}" y="{H-6}" text-anchor="middle" font-family="B" font-size="12" fill="{MUT}">{i+1}′</text>'
    ya=H-24-(138-base)*sc
    return s+f'<line x1="6" x2="{W-6}" y1="{ya:.1f}" y2="{ya:.1f}" stroke="{COR}" stroke-width="2" stroke-dasharray="6 4"/></svg>'
ORDER=[]
def add(k,w,h,svg): SVG[k]=(w,h,svg);ORDER.append(k);return f'cid:att{len(ORDER)-1}'
FIXES={'hero','ok','ko','suite','mini'}  # images fixes rangées dans le dépôt (trail/NOM.png)
CID={'hero':add('hero',600,300,hero()),'ok':add('ok',30,21,blaze('ok')),'ko':add('ko',30,21,blaze('ko')),'suite':add('suite',44,31,blaze('turn',44)),'mini':add('mini',22,14,mini())}
# ---------- HTML
BC="font-family:'Barlow Condensed','Arial Narrow',Arial,sans-serif;font-weight:800;";TX="font-family:Barlow,Calibri,Arial,sans-serif;"
def img(c,w,h,alt,st=''): return f'<img src="{c}" width="{w}" height="{h}" alt="{esc(alt)}" style="display:block;border:0;width:{w}px;max-width:100%;height:auto;{st}">'
def T(x,st='',bg=''): return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"'+(f' bgcolor="{bg}"' if bg else '')+f' style="border-collapse:separate;{"background-color:"+bg+";" if bg else ""}{st}">{x}</table>'
def H2(t,sert=''):
    s=f'<tr><td style="padding:30px 24px 12px">'+T(f'<tr><td width="30" valign="middle">{img(CID["mini"],22,14,"")}</td><td valign="middle" style="{BC}font-style:italic;font-size:24px;color:{INK}">{esc(t)}</td></tr>')
    if sert: s+=f'<div style="{TX}font-size:13px;color:{MUT};padding-top:4px">À quoi ça sert : {esc(sert)}</div>'
    return s+'</td></tr>'
def stat(v,u,l,bb=True): return f'<td width="50%" valign="top" style="padding:14px 8px 12px 0;{"border-bottom:1px solid #D7ECE8;" if bb else ""}"><div style="{BC}font-size:48px;line-height:1;color:{INK}">{esc(v)}<span style="font-size:19px;color:{LAC}"> {esc(u)}</span></div><div style="{TX}font-size:12px;letter-spacing:1.5px;color:{MUT};padding-top:6px">{esc(l)}</div></td>'
def rule(ok,t,v):
    lab,col=("TENU",LACF) if ok else ("À REVOIR",CORF)
    bd='border-bottom:1px solid #E3F1EE'
    return f'<tr><td width="42" valign="middle" style="padding:12px 0;{bd}">{img(CID["ok" if ok else "ko"],30,21,lab)}</td><td valign="middle" style="padding:12px 8px;{bd};{TX}"><div style="font-weight:600;font-size:15px;color:{INK}">{esc(t)}</div><div style="font-size:13px;color:{MUT}">{esc(v)}</div></td><td align="right" valign="middle" style="padding:12px 0;{bd};{BC}font-size:13px;letter-spacing:1px;color:{col};white-space:nowrap">{lab}</td></tr>'
def box(bg,col,t,x): return '<tr><td style="padding:12px 24px 0">'+T(f'<tr><td style="padding:18px 20px;{TX}"><div style="{BC}font-size:13px;letter-spacing:2px;color:{col}">{esc(t)}</div><div style="font-size:16px;line-height:1.45;color:{INK};padding-top:6px">{esc(x)}</div></td></tr>','border-radius:18px',bg)+'</td></tr>'
def legend(z): return T('<tr>'+''.join(f'<td style="{TX}font-size:12px;color:{MUT};padding-top:8px;white-space:nowrap"><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="display:inline-table;vertical-align:middle"><tr><td width="12" height="8" bgcolor="{c}" style="background-color:{c};font-size:0;line-height:0;border-radius:2px">&nbsp;</td></tr></table>&nbsp;{l} · {v:.0f} %</td>' for c,l,v in [(LAC,'≤ 138',z[0]),(SUN,'139-145',z[1]),(COR,'&gt; 145',z[2])])+'</tr>')
rows=[f'<tr><td bgcolor="#0A4D5C" style="background-color:#0A4D5C;padding:30px 24px 0;border-radius:26px 26px 0 0;{TX}"><div style="font-weight:600;font-size:12px;letter-spacing:3px;color:{LAG}">{esc(P["surtitre"]).upper()}</div><div style="{BC}font-style:italic;font-size:42px;line-height:1.05;color:#ffffff;padding-top:10px">{esc(P["titre1"])}<br><span style="color:{SUN}">{esc(P["titre2"])}</span></div></td></tr>',
 f'<tr><td style="padding:0;line-height:0">{img(CID["hero"],600,300,"Dent du Chat au soleil couchant sur le lac du Bourget","width:100%")}</td></tr>']
if P.get('alerte'): rows.append(box('#FFECEC',CORF,'ALERTE RÉCUPÉRATION',P['alerte']))
for i,S in enumerate(P.get('sorties',[])):
    rows.append(f'<tr><td style="padding:28px 24px 0;{TX}"><div style="font-weight:600;font-size:12px;letter-spacing:3px;color:{MUT}">{esc(S["libelle"]).upper()}</div><div style="padding-top:12px">'+T(f'<tr><td width="34" style="padding:7px 0 7px 14px">{img(CID["ok"],24,17,"")}</td><td style="padding:7px 16px 7px 8px;{TX}font-weight:600;font-size:14px;color:{INK};white-space:nowrap">{sum(b["ok"] for b in S["balises"])} balise(s) tenue(s) sur {len(S["balises"])}</td></tr>','width:auto;border-radius:99px',ECU).replace('width="100%" ','')+'</div></td></tr>')
    st=S['stats'];rows.append('<tr><td style="padding:4px 24px 0">'+T('<tr>'+stat(st['duree'],'min','DURÉE')+stat(st['dist'],'km','DISTANCE')+'</tr><tr>'+stat(st['dplus'],'m D+','DÉNIVELÉ',False)+stat(st['fc'],'bpm',f'FC MOY. · MAX {st["fcmax"]}',False)+'</tr>')+f'<div style="{TX}font-size:13px;color:{MUT};padding-top:6px">À quoi ça sert : le volume de la sortie (durée, distance, dénivelé) et l\'effort de ton cœur.</div></td></tr>')
    if S.get('csv') and i>0 and S.get('zones'):
        rows.append(H2('Ton cœur par zone','le temps passé sous 138, entre 139 et 145, et au-dessus de 145.'))
        rows.append(f'<tr><td style="padding:0 24px">{legend(S["zones"])}<div style="{TX}font-size:12px;color:{MUT};padding-top:6px">Profil réservé à la 1re sortie du jour (Gmail limite à 10 images par mail).</div></td></tr>')
    elif S.get('csv'):
        c=add(f'profil{i}',552,170,profile(S['csv']));rows.append(H2('Ton parcours, coloré par ton cœur','voir où ton cœur est passé au-dessus de 138 (jaune) et de 145 (corail) ; les % donnent le temps passé dans chaque zone.'))
        rows.append(f'<tr><td style="padding:0 24px">{img(c,552,170,"Profil de la sortie coloré selon la fréquence cardiaque","width:100%")}{legend(S["zones"])}</td></tr>')
    if S.get('dix') and i>0:
        rows.append(H2(f'Tes {len(S["dix"])} premières minutes','vérifier un départ en douceur : ton cœur doit rester sous 138.'))
        rows.append(f'<tr><td style="padding:0 24px;{TX}font-size:14px;color:{INK}">FC moyenne par minute : '+", ".join(f"{v:.0f}" for v in S["dix"])+f'<div style="font-size:12px;color:{MUT};padding-top:6px">Graphique réservé à la 1re sortie du jour (Gmail limite à 10 images par mail).</div></td></tr>')
    elif S.get('dix'):
        c=add(f'dix{i}',552,170,dix(S['dix']));rows.append(H2(f'Tes {len(S["dix"])} premières minutes','vérifier un départ en douceur : ton cœur doit rester sous 138 (pointillé).'))
        rows.append(f'<tr><td style="padding:0 24px">{img(c,552,170,"FC moyenne par minute : "+", ".join(f"{v:.0f}" for v in S["dix"]),"width:100%")}<div style="{TX}font-size:12px;color:{MUT};padding-top:6px">FC moyenne par minute. Pointillé corail : alarme 138.</div></td></tr>')
    rows.append(H2('Tes balises','les règles de ton plan, une par une : tenues ou à revoir, avec le chiffre qui le montre.'));rows.append('<tr><td style="padding:0 24px">'+T(''.join(rule(b['ok'],b['titre'],b['detail']) for b in S['balises']))+'</td></tr>')
    rows.append(box(ECU,LACF,'LE BON POINT',S['bon_point']));rows.append(box('#FFECEC',CORF,'À CORRIGER',S['a_corriger']))
R=P.get('recup')
if R:
    rows.append(H2(f'Ta récupération ({R["date"]})','savoir si tu es reposé : pouls au repos, VFC de nuit et sommeil, comparés à tes 28 derniers jours ; courbe = 7 derniers jours.'))
    cells=''
    for k,lab,u in [('pouls','POULS REPOS',''),('vfc','VFC NUIT','ms'),('sommeil','SOMMEIL','h')]:
        c=add(f'sp_{k}',150,40,spark(R['series'][k]));v=R[k]
        cells+=f'<td width="33%" valign="top" style="padding:16px 8px;{TX}"><div style="font-size:11px;letter-spacing:1.5px;color:{MUT}">{lab}</div><div style="{BC}font-size:32px;line-height:1.1;color:{INK}">{esc(v)}<span style="font-size:15px;color:{LAC}"> {u}</span></div>{img(c,150,40,"tendance 7 jours","width:100%;max-width:150px")}<div style="font-size:12px;color:{MUT};padding-top:2px">{esc(R["ref_"+k])}</div></td>'
    rows.append('<tr><td style="padding:0 24px">'+T('<tr>'+cells+'</tr>','border-radius:18px',SAB)+'</td></tr>')
if P.get('propositions'): rows.append(box(SAB,'#7A5A00','PROPOSITION (NON APPLIQUÉE)',P['propositions']))
if P.get('suite'):
    s=P['suite'];rows.append('<tr><td style="padding:26px 24px 0">'+T(f'<tr><td width="64" valign="middle" style="padding:22px 0 22px 20px">{img(CID["suite"],44,31,"La suite")}</td><td valign="middle" style="padding:22px 20px 22px 12px;{TX}"><div style="font-weight:600;font-size:12px;letter-spacing:3px;color:{LAG}">PROCHAINE BALISE</div><div style="{BC}font-style:italic;font-size:28px;line-height:1.1;color:#ffffff;padding:4px 0">{esc(s["titre"])}</div><div style="font-size:15px;color:#CFEDE8">{esc(s["defi"])}</div></td></tr>','border-radius:22px',AB)+'</td></tr>')
F=P.get('fichiers',[])
frows=''.join(f'<tr><td style="padding:10px 0;border-bottom:1px solid #E3F1EE;{TX}"><div style="font-weight:600;font-size:14px;color:{INK};word-break:break-word">{esc(f["titre"])}</div><div style="font-size:12px;color:{MUT}">{esc(f.get("dossier","HealthFit"))} · {esc(f.get("date",""))} · {esc(f.get("taille",""))}</div></td><td align="right" valign="middle" style="padding:10px 0 10px 8px;border-bottom:1px solid #E3F1EE;{BC}font-size:12px;letter-spacing:1px;color:{LACF if f.get("ok",True) else CORF};white-space:nowrap">{esc(f.get("statut","TRAITÉ")).upper()}</td></tr>' for f in F)
rows.append(H2('Nouveaux fichiers HealthFit','la preuve que les exports automatiques de ta montre arrivent bien dans le Drive.'))
rows.append('<tr><td style="padding:0 24px">'+(T(frows) if F else f'<div style="{TX}font-size:15px;color:{INK}">Aucun nouveau fichier.</div>')+f'<div style="{TX}font-size:12px;color:{MUT};padding-top:8px">{esc(P.get("fichiers_note",""))}</div></td></tr>')
rows.append(f'<tr><td style="padding:14px 24px 0;{TX}font-size:14px;color:{MUT}">{esc(P.get("maj",""))}</td></tr>')
today=dt.date.fromisoformat(P['aujourdhui']);j=lambda d:(dt.date.fromisoformat(d)-today).days
rows.append(f'<tr><td align="center" style="padding:26px 24px 30px;{TX}"><div style="{BC}font-size:15px;letter-spacing:2px;color:{INK}">NÉPHAZ <span style="color:{LAC}">J-{j("2027-03-06")}</span> · ANNECY <span style="color:{LAC}">J-{j("2027-05-30")}</span></div><div style="font-size:12px;color:{MUT};padding-top:6px">Coach Trail · style « Lac du Bourget · Balises »</div></td></tr>')
html=f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;padding:0;background-color:#E2F4F1"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#E2F4F1" style="background-color:#E2F4F1"><tr><td align="center" style="padding:16px 8px">'+T('\n'.join(rows),'max-width:600px;border-radius:26px','#ffffff')+'</td></tr></table></body></html>'
(OUT/'mail.html').write_text(html)
# images fixes : depuis le dépôt ; les autres (et les fixes si le dépôt ne répond pas) sont dessinées
A_DESSINER=[k for k in ORDER if not (k in FIXES and curl(DEPOT+f'trail/{k}.png',OUT/f'img/{k}.png'))]
if A_DESSINER or APERCU:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();g=b.new_page(device_scale_factor=2)
        for k in A_DESSINER:
            w,h,s=SVG[k];g.set_viewport_size({'width':w,'height':h})
            g.set_content(f'<html><head><style>{CSS}body{{margin:0;background:transparent}}svg{{display:block}}</style></head><body>{s}</body></html>');g.evaluate('document.fonts.ready');g.wait_for_timeout(120)
            g.screenshot(path=str(OUT/f'img/{k}.png'),omit_background=True,clip={'x':0,'y':0,'width':w,'height':h})
        if APERCU:
            prev=html
            for i,k in enumerate(ORDER): prev=prev.replace(f'cid:att{i}"',(OUT/f'img/{k}.png').resolve().as_uri()+'"')
            (OUT/'apercu.html').write_text(prev);g.set_viewport_size({'width':640,'height':900});g.goto((OUT/'apercu.html').resolve().as_uri());g.wait_for_timeout(300)
            g.screenshot(path=str(OUT/'apercu.png'),full_page=True)
        b.close()
att=[{'content':f'sha256:{hashlib.sha256((OUT/f"img/{k}.png").read_bytes()).hexdigest()}:{(OUT/f"img/{k}.png").resolve()}','filename':f'{k}.png','mimeType':'image/png','inline':True} for k in ORDER]
json.dump(att,open(OUT/'attachments.json','w'),indent=1)
print('OK',OUT/'mail.html',len(ORDER),'images dont',len(ORDER)-len(A_DESSINER),'prises dans le dépôt')
