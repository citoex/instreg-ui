"""Reproducible, offline institutional network reconstruction. Python 3.10+ standard library."""
from itertools import combinations,product
from datetime import date
from calendar import monthrange
from pathlib import Path
import csv,json,sys
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8-sig'))
def compact(a):return json.dumps(a,ensure_ascii=False,separators=(',',':'))
I=read('registry.json')
R=[{"id":"AS","name":"ASEAN"},{"id":"AU","name":"Australia"},{"id":"BD","name":"Bangladesh"},{"id":"BN","name":"Brunei"},{"id":"CA","name":"Canada"},{"id":"CK","name":"Cook Islands"},{"id":"CL","name":"Chile"},{"id":"CN","name":"China"},{"id":"EA","name":"EAEU"},{"id":"EU","name":"European Union"},{"id":"FJ","name":"Fiji"},{"id":"FM","name":"Micronesia"},{"id":"HK","name":"Hong Kong"},{"id":"ID","name":"Indonesia"},{"id":"IN","name":"India"},{"id":"JP","name":"Japan"},{"id":"KH","name":"Cambodia"},{"id":"KI","name":"Kiribati"},{"id":"KP","name":"North Korea"},{"id":"KR","name":"South Korea"},{"id":"LA","name":"Laos"},{"id":"LK","name":"Sri Lanka"},{"id":"MH","name":"Marshall Islands"},{"id":"MM","name":"Myanmar"},{"id":"MN","name":"Mongolia"},{"id":"MO","name":"Macao"},{"id":"MX","name":"Mexico"},{"id":"MY","name":"Malaysia"},{"id":"NR","name":"Nauru"},{"id":"NU","name":"Niue"},{"id":"NZ","name":"New Zealand"},{"id":"PE","name":"Peru"},{"id":"PG","name":"Papua New Guinea"},{"id":"PH","name":"Philippines"},{"id":"PK","name":"Pakistan"},{"id":"PW","name":"Palau"},{"id":"RU","name":"Russia"},{"id":"SB","name":"Solomon Islands"},{"id":"SG","name":"Singapore"},{"id":"TH","name":"Thailand"},{"id":"TL","name":"Timor-Leste"},{"id":"TO","name":"Tonga"},{"id":"TV","name":"Tuvalu"},{"id":"TW","name":"Taiwan"},{"id":"US","name":"United States"},{"id":"VN","name":"Viet Nam"},{"id":"VU","name":"Vanuatu"},{"id":"WS","name":"Samoa"}]
A={r['l']:r for r in I['adb']}
nodes=[r['id'] for r in R]
N={r['id']:r for r in R}
def pair(a,b):
    assert a in N and b in N and a!=b,(a,b)
    return ''.join(sorted((a,b)))
def comb(keys):return list(combinations(keys.split(),2))
def cross(left,right):return list(product(left.split(),right.split()))
def one(two):return [(two[:2],two[2:])]
start='2019-05-31'
end='2026-12-23'
dates=[start]+[f'{y}-12-31' for y in range(2019,2026)]+[end]
def interval(t):
    parts=[int(v) for v in t.split('-')]
    y,m,d=(parts+[0,0])[:3]
    assert not d or m
    lo=date(y,m or 1,d or 1)
    hi=date(y,m or 12,d or monthrange(y,m or 12)[1])
    return lo.isoformat(),hi.isoformat()
def normalize(t):
    x=[int(v) for v in t.split('-')]
    return '-'.join(f'{v:02d}' for v in x if v)
stages=dict(P='Proposal or study',F='Framework',N='Talks recorded',C='Negotiations concluded',S='Signed',B='Accession deposited',V='Provisional application',A='In force',H='On hold',D='Ended without entry',W='Withdrew or did not join',X='Superseded',U='Application unresolved',Q='Non-application reported',T='Trade suspended',J='Partial withdrawal of preferences',G='Accession working group',M='Membership only',L='Recorded milestone',R='Application requested')
stageMap={'Signed and In Effect':'A','Signed but not yet In Effect':'S','Negotiations launched':'N','Proposed/Under consultation and study':'P','(FA) signed':'F','Discontinued':'D'}
route={}
inst={}
src=I['sources']
for l,r in A.items():
    src['a'+str(l)]=['ADB ARIC · '+r['name'],r.get('detail') or r['url']]
def ar(l):return 'a'+str(l)
def adbev(l,keep='PFNCSAD'):
    return [(stageMap[s]+normalize(t),ar(l)) for s,t in A[l]['milestones'] if stageMap[s] in keep]
def seq(codes,refs):return [(v,refs) for v in codes.split()]
def register(key,name,design,note='',refs=''):
    key=str(key)
    assert key not in inst,key
    inst[key]=dict(name=name,design=design,note=note,sources=refs.split())
    return key
def standard(l,note='',refs='',name=None,design='bilateral'):
    return register(str(l),name or A[l]['name'].replace('[, China]','').replace('People’s Republic of China','China'),design,note,ar(l)+' '+refs)
def put(k,pairs,events,scope='core',note='',refs='',direction=''):
    k=str(k)
    tmp={}
    for token,s in events:
        st=token[0]
        assert st in stages,token
        dt=normalize(token[1:])
        assert interval(dt)[0]<=end,(k,dt)
        tmp.setdefault((dt,st),set()).update(s.split())
    timeline=[[dt,st,sorted(v)] for (dt,st),v in tmp.items()]
    timeline.sort(key=lambda t:(interval(t[0])[1], 'PFNRGCBSMAVLHJTUQDWX'.find(t[1])))
    assert timeline,k
    for a,b in pairs:
        p=pair(a,b)
        assert k not in route.setdefault(p,{}),(k,p)
        route[p][k]=dict(scope=scope,events=timeline,note=note,refs=refs.split(),direction=(a+'>'+b if direction else ''))
def add(k,name,actors,codes,refs,note='',scope='core',design='bilateral',pairs=None):
    k=register(k,name,design,note,refs)
    put(k,pairs if pairs is not None else (comb(actors) if ' ' in actors else one(actors)),seq(codes,refs),scope)
special={374,376,385,395,438,476,498,499,505,526,702,769,821,852,853,855,963,964,966,1004,1006,1095,1097,1098}
# Selected ADB discrepancies. A keep string specifies the stages retained from the record.
fix={}
def change(l,keep,extra,refs,note=''):
    assert l not in fix
    fix[l]=(keep,extra,refs,note)
change(415,'A','','','Retroactive entry predates signature in the registry. The entry date is used for the panel.')
change(397,'','N2007-07 S2008-07-30 A2009-03-06','auscl0 WTO')
change(404,'','S2019-03-26 A2020-01-17','WTO')
change(406,'','N2011-05 H2016 N2021','aunz0 aunz1','Comprehensive talks are separate from ECTA.')
change(377,'PN','C2026-11-15','caas0')
change(379,'','N2007 H2009','euas0','Region-to-region talks paused. Bilateral EU negotiations have distinct identifiers.')
change(401,'PN','C2026-03-24','eua0')
change(494,'PN','C2024-12-02 S2025-09-24 A2026-12-01','cain0 WTO','The 2024 announcement was conclusion of negotiations. Signature followed in 2025.')
change(501,'PN','H2014','eanz0','The negotiating party was the predecessor customs union. EA is an explicit continuity assumption.')
change(515,'PNS','','ais0','Goods and framework components signed. Services and investment track remains separate. No whole-agreement entry inferred.')
change(522,'PN','S2025-06-27 A2026-07-22','eamn20','Interim, limited coverage.')
change(558,'PN','S2024-11-15 A2026-09-01','WTO')
change(565,'','S2022-04-02 A2022-12-29','iss1 WTO','Interim ECTA. The broader negotiation continues on a separate track.')
change(567,'PN','N2022-03-11 H2023-09 N2026-03-02 C2026-12-12','caind0 ftaind0 can0','Successive rounds of the Canada–India partnership process.')
change(576,'N','N2025-08-20','eain0','The early register entry and the 2025 terms of reference are retained as separate observations.')
change(580,'PN','H2013 N2022 C2026-01-27 S2026-12-16','ipu0 euin0')
change(596,'PND','','indnz0','Original talks. For the new mandate see NZIN2.')
change(609,'P','','','Potentially duplicates the EAEU track. Excluded from the projection.')
change(614,'PFNS','A2000-03-01','indiaef0')
change(619,'N','','indth0','Full FTA talks are distinct from the early harvest.')
change(632,'PN','S2017-12-14 A2019-08-10','WTO')
change(636,'PN','S2025-12-21','eaid0 eaid24','Signature is documented. Application has not been established by the cutoff.')
change(639,'PN','C2025-09-23 S2026-11-21','euid0')
change(655,'PFNS','A2013-09-01','WTO indopak0','Preferential arrangement alongside the broader negotiation.')
change(654,'','P2018-01 N2019-08','pakin0','First joint negotiating committee meeting in August. Distinct from IP-PTA.')
change(961,'PD','P2017-11','shortfta0','US confirmation of exploratory interest. The ADB discontinuation concerns a prospective FTA.')
change(657,'PN','S2025-08-11','idpe20')
change(677,'P','N2024-05 C2025-12-22 S2026-02-06','jpb2')
change(679,'PN','N2014','pacific0','A further round is documented in 2014. Continuation is unverified.')
change(700,'PN','H2004','jpk1','The bilateral pause coexists with trilateral negotiations.')
change(754,'PN','S2026-06-10','eukrd0')
change(762,'PN','C2025-10-27','krmy1')
change(765,'PN','H2008 N2022-03-01','krmex0','Announcement of resumption after a fourteen-year interruption.')
change(774,'PNS','A2024-12-31','nkr0')
change(796,'','S2024-04-08 A2025-02-24','vnla1','Revised trading arrangement. Earlier agreement logged separately.')
change(799,'PN','H2012 N2025-01-20','eumy0')
change(815,'PN','N2008-07','brunei0','Latest round traced here. Subsequent continuation unverified.')
change(826,'PN','C2026-07-09','krmn1','Agreement in principle only.')
change(828,'','S2013-05-22 H2021-03-29','mmx0','US record identifies the 2013 framework as TIFA. Engagement suspended in 2021.')
change(848,'','S2005-04-19 A2005-07-01','nzth1 WTO')
change(907,'PNS','A2019-10-25','eacn4','Non-preferential cooperation.')
change(952,'P','N2025-10-26 C2026-11-14','phn0 caph0')
change(954,'P','N2024-12-06','chphil0')
change(955,'PN','H2017 N2024 C2026-09-22','phEU20')
change(970,'PN','H2009-11','cans0')
change(1011,'PN','S2024-02-03','lkt0 lkt2','No verified entry date in this reconstruction.')
change(1064,'','S2023-06-01 A2024-12-09','tws0 tws1','First agreement under the 21st-Century Trade Initiative.')
change(1075,'P','N2025-10-30','cpe0')
change(1084,'PN','H2014 N2023 N2026-09','eath1 ueuth1')
change(1093,'PN','H2006','ttri0')
change(1120,'','S2015-05-29 A2016-10-05','WTO')
scopes={428:'framework',506:'framework',609:'duplicate',718:'digital',754:'digital',778:'digital',819:'compact',823:'compact',828:'framework',889:'framework',895:'compact',907:'framework',975:'digital',1064:'framework'}
limited={417,522,569,655,720,794,950,1089}
scopes.update({l:'partial' for l in limited})
for l,r in A.items():
    if l in special:continue
    keep,extra,refs,note=fix.get(l,('PFNCSAD','','',''))
    standard(l,note,refs,'Myanmar–US Trade and Investment Framework Agreement' if l==828 else None,design='bloc' if l in {386,388,392,394} else 'bilateral')
    put(l,one(r['pair']),adbev(l,keep)+seq(extra,refs),scopes.get(l,'core'))
# A co-membership inference is distinct from pair-specific application.
ten='BN KH ID LA MY MM PH SG TH VN'
def cohorts(key,anchor,d):
    result={anchor:d}
    for t,actors in I['cohorts'][key].items():
        result.update({a:t for a in actors.split()})
    return result
def phased(k,join,events,refs,scope='core',late=None):
    for a,b in combinations(join,2):
        t=max(join[a],join[b])
        e=events
        if late:e=late(a,b)
        put(k,[(a,b)],e+(seq('A'+t,refs) if t!='pending' else []),scope)
standard(374,'Internal goods regime of the historical ten. A common ATIGA date suffices for the 2019 baseline. Later ASEAN membership alone does not generate a trade route.','asea0','ASEAN Free Trade Area · ATIGA','regional')
put(374,comb(ten),seq('A2010-05-17','asea0'))
standard(376,'Two external bloc relationships in the direct view. Member applications and the parallel Australia–New Zealand route are available as mediated paths.','AANZ aan0 ausft0',design='bloc')
put(376,cross('AS','AU NZ'),seq('S2009-02-27 A2010-01-01','AANZ'))
anz=cohorts('ANZ','AU','2010-01-01')
for a,b in cross('AU NZ',ten)+[('AU','NZ')]:
    put(376,[(a,b)],seq('S2009-02-27 A'+max(anz[a],anz[b]),'AANZ aan0'),'mediated')
for l in (386,388,392,394):
    ref={386:'asaind0',388:'asjap0',392:'aschn0',394:'askor3 askor1'}[l]
    put(l,cross(ten,A[l]['pair'][2:]),seq('A2019-05-31',ar(l)+' '+ref),'mediated','Cohort inference by the baseline from the bloc roster. Member-specific commencement dates are not assigned.')
standard(385,'Bloc date is first application. Bilateral implications through ASEAN are displayed separately.','ahk0 ahk1',design='bloc')
put(385,one('ASHK'),adbev(385))
for t,m in [('2019-06-11','LA MM SG TH VN'),('2019-10-13','MY'),('2020-05-12','PH'),('2020-07-04','ID'),('2020-10-20','BN'),('2021-02-12','KH')]:
    put(385,cross('HK',m),adbev(385,'S')+seq('A'+t,'ahk1 ahk0'),'mediated')
standard(395,'Goods preferences. Common six-member cohort coded by May 2019. Mongolia added in 2021. Pair dates are inferred at the agreement level.','apta0 apm0 apta2',design='regional')
put(395,comb('BD CN IN KR LA LK'),seq('A2019-05-31','apta2 a395'),'partial','Baseline observation only. Original entry predates this observation.')
put(395,cross('MN','BD CN IN KR LA LK'),seq('A2021-01-01','apta0 apm0'),'partial')
standard(438,'Parallel tracks with three in-frame Pacific Alliance members. The 2022 signature is attributed only to Singapore. Colombia is outside the roster.','apc0 sgpa0',design='bloc')
put(438,cross('AU NZ CA','MX CL PE'),seq('N2017-06','a438 apc0'))
standard(476,'BIMSTEC framework. No tariff activation inferred.',design='regional')
put(476,comb('BD IN LK MM TH'),adbev(476))
standard(498,'Original eleven. A pair starts on the later cohort date. The UK is outside the fixed node set.','CPT',design='regional')
cpt=cohorts('CPT','AU','2018-12-30')
phased(498,cpt,seq('S2018-03-08','CPT'),'CPT')
for l in (499,505,526,966,963,1095):
    standard(l,'No pair projection. Proposal geography or participant-specific implementation is insufficiently established.',design='unprojected')
standard(702,'A trilateral negotiating process, coded separately from bilateral tracks. The 16th round was held in November 2019.','jpkr0',design='regional')
put(702,comb('CN JP KR'),adbev(702)+seq('N2019-11','jpkr0'))
standard(769,'Korean negotiations with the Pacific Alliance. No linkage between candidates.',design='bloc')
put(769,cross('KR','MX CL PE'),adbev(769))
standard(821,'The original three joined before Fiji.','msg0',design='regional')
put(821,comb('PG SB VU'),seq('A1993','msg0'))
put(821,cross('FJ','PG SB VU'),seq('A1996','msg0'))
standard(852,'EU–Pacific interim EPA. Provisional application is identified separately from final entry. Niue is pending at cutoff.','euPac0',design='bloc')
for a,e in {'PG':'S2009-07-30 V2009-12-20','FJ':'S2009-12-11 V2014-07-28','WS':'B2018-12-21 V2018-12-31','SB':'B2020-05-07 V2020-05-17','NU':'B2026-12-14'}.items():
    put(852,[('EU',a)],seq(e,'euPac0'))
standard(853,'Fourteen concluded. Eleven signed. Nauru remains at signature. Two further participants made no market-access offers.','PAC NAU pacerlist1 pals1 eaft0',design='regional')
pac=cohorts('PAC','AU','2020-12-13')
phased(853,pac,[],'PAC pacerlist1',late=lambda a,b:adbev(853,'PN')+seq('C2017-04-20','pals1')+seq('S'+('2017-09-07' if 'VU' in (a,b) else '2017-06-14'),'PAC NAU pacerlist1'))
concluded=list(pac)+['FM','PW','MH']
for a,b in combinations(concluded,2):
    if a not in pac or b not in pac:
        put(853,[(a,b)],seq('C2017-04-20','pals1 pals0 eaft0'),note='Negotiations concluded. No later signature identified for at least one counterpart.')
for a,b in combinations(concluded+['FJ','PG'],2):
    if a not in concluded or b not in concluded:
        put(853,[(a,b)],seq('W2017-04-20','eaft0 pals1'),note='Fiji and Papua New Guinea participated without submitting market-access offers. W marks absence at conclusion. No formal withdrawal date assumed.',refs='eaft0')
standard(855,'PICTA. Eleven dated parties in the WTO record. Micronesia, Palau and Marshall Islands have party or signatory evidence without dated application in that register. Legal participation does not establish practical use.','picta0 picta1',design='regional')
pic={a:'2003-04-13' for a in 'CK FJ NR NU WS TO'.split()}
pic.update(SB='2003-07-02',KI='2003-07-04',PG='2003-09-04',VU='2005-07-21',TV='2008-05-16')
phased(855,pic,[],'picta0')
for a,b in combinations(list(pic)+['FM','PW','MH'],2):
    if ('FM' in (a,b)) and (a in pic or b in pic):
        put(855,[(a,b)],seq('S2001-08-18','picfm3 picta0'),note='Micronesia is an original signatory. Ratification was outstanding in the IMF account. No later date is imputed.')
    elif a not in pic or b not in pic:
        put(855,[(a,b)],seq('U2026-12-23','picta0'),'context','Undated party evidence. This is the review date, with no imputed 2019 status.')
standard(964,'RCEP. Formal membership and counterpart application are distinct. The 14-member projection uses the later date. Myanmar requires separate partner evidence. India participated in talks only.','R0 RJ RM rit0 rmm21 rindia1 foot0',design='regional')
rc=cohorts('RCEP','JP','2022-01-01')
for a,b in combinations(rc,2):
    e=seq('N2013-05-09 S2020-11-15','a964 R0')
    if 'MM' in (a,b):
        e+=seq('U2022-03-03','rit0')
        if 'JP' in (a,b): e+=seq('Q2022-03-03','RM rit0')
        if 'CN' in (a,b): e+=seq('A2022-05-01','rmm21')
        if 'SG' in (a,b): e+=seq('A2022-03-04','myasin0 myalaa0')
        if 'VN' in (a,b): e+=seq('A2022-03-04','myavt0')
        if 'KR' in (a,b): e+=seq('Q2026-05','myak0')
        if 'NZ' in (a,b): e+=seq('Q2022-03-03','nzmya1 rit0')
    else:e+=seq('A'+max(rc[a],rc[b]),'RJ rit0')
    put(964,[(a,b)],e,note=('Myanmar entered the Secretariat roster on 3 March 2022. Counterpart application requires independent confirmation.' if 'MM' in (a,b) else ''))
put(964,cross('IN',' '.join(rc)),seq('N2013-05-09','a964')+seq('W2019-11-04','rindia1 foot0'))
standard(1004,'Formal SAFTA relationships. Trade interruption between India and Pakistan is flagged separately.','south0',design='regional')
for a,b in comb('BD IN LK PK'):
    put(1004,[(a,b)],adbev(1004)+(seq('T2019-08-07','south0') if {a,b}=={'IN','PK'} else []),'core','Trade suspended. No treaty exit inferred.' if {a,b}=={'IN','PK'} else '')
standard(1006,'Nonreciprocal preferences for qualifying island exports to two destinations. Current customs lists are backcast as a separate sensitivity layer. Palau is absent from both.','nzis0 spa0',design='directional')
put(1006,cross('CK FJ KI MH FM NR NU PG WS SB TO TV VU','AU NZ'),seq('A2019-05-31','spa0 nzis0'),'one-way','Assumed stable at baseline from current lists. Arrow indicates eligible export direction.',direction='yes')
standard(1097,'Original TPP never took effect. D marks ADB discontinuation. US pairs record the earlier withdrawal. The CPTPP has a distinct identity.','TPP AUS tppa0',design='regional')
put(1097,comb(' '.join(cpt)),seq('S2016-02-04','TPP')+seq('D2018-03-23','a1097'))
put(1097,cross('US',' '.join(cpt)),seq('S2016-02-04','TPP')+seq('W2017-01','tppa0 TPP'))
standard(1098,'Original P4. All four active by the observation window.',design='regional')
put(1098,comb('BN CL NZ SG'),seq('A2006','a1098'))
add('INCL2','India–Chile CEPA · broader negotiation','INCL','P2025-05-08 N2025-05-26','cerpa0','Separate from the existing limited bilateral preference.')
add('NZIN2','New Zealand–India FTA · new mandate','NZIN','N2025-03-17 S2026-04-27 A2026-10-20','indiaNZ20 indnz0 WTO','Earlier mandate preserved in 596.')
add('IDTH','India–Thailand early harvest','INTH','S2003-10-09 A2004-09-01','indth0','Limited preferences under the framework.','partial')
add('KID','Indonesia–Korea CEPA','IDKR','N2012 H2014 N2019-02-19 S2020-12-18 A2023-01-01','krinc0 WTO','WTO gives 1 January. Indonesia describes implementation on 2 January. The panel is unchanged.')
add('LV1','Laos–Viet Nam · previous agreement','LAVN','S2015-03-03 A2015-10-03 X2025-02-24','vnold0 vnold3 vnla1','Replaced in this series by the 2024 revision when effective.')
add('NAF','NAFTA','CA MX US','A1994-01-01 X2020-07-01','nafta0 usmx0','Predecessor replaced on the same day.','core','regional')
add('USM','USMCA / CUSMA / T-MEC','CA MX US','S2018-11-30 A2020-07-01','WTO usmx0','','core','regional')
add('PA','Pacific Alliance · Additional Protocol','CL MX PE','S2014-02-10 A2016-05-01','WTO','Colombia is outside the roster.','core','regional')
register('PAS','Pacific Alliance–Singapore FTA','bloc','Only Chile and Peru had documented entry with Singapore by the cutoff.','sgpa0 S0')
for a in ['CL','MX','PE']:
    put('PAS',[(a,'SG')],seq('N2017-06','apc0 a438')+seq('S2022-01-26'+(' A2025-05-03' if a!='MX' else ''),'S0 sgpa0'))
for ab,title,codes,refs in [
 ('CACL','Canada–Chile','A1997-07-05','pact1 caft0'),('CAPE','Canada–Peru','A2009-08-01','bica1'),('USPE','US–Peru TPA','A2009-02-01','uspe0'),('USCL','US–Chile','A2004-01-01','per0'),('MXPE','Mexico–Peru','A2012-02-01','mxpe1'),('MXCL','Chile–Mexico','A1999-08-01','mxc1'),('PECL','Peru–Chile','A2009-03-01','bicl1'),
 ('EUCA','EU–Canada CETA','S2016-10-30 V2017-09-21','caeu0 WTO'),('EUPE','EU–Andean agreement · Peru','V2013-03-01 A2024-11-01','euperu2 WTO'),('EUCL','EU–Chile · original trade pillar','A2003 X2025-02-01','euchile0 WTO'),('EUMX','EU–Mexico · existing trade pillar','A2000','eumx0 WTO')]:
    add(ab,title,ab,codes,refs+' WTO')
add('EUC2','EU–Chile Interim Trade Agreement','EUCL','S2023-12-13 A2025-02-01','euchile0 WTO','Successor to the earlier trade pillar.')
add('EUM2','Modernised EU–Mexico agreement','EUMX','S2026-05-22','eumx0','Signature alongside the existing agreement.')
add('TTIP','Transatlantic Trade and Investment Partnership','EUUS','N2013 D2016','euus0','Ended without conclusion in 2016. Directives declared obsolete on 15 April 2019.')
add('EUS2','EU–US reciprocal trade framework','EUUS','F2025-08-21','ttip20','Separate from TTIP.','framework')
add('ECFA','Cross-Strait ECFA','CNTW','S2010-06-29 A2010-09-12 J2024-06-15','twcn20 tcross0 twcn4','Partial suspension of concessions on a basket of goods. Neither a full withdrawal nor a comprehensive FTA.','partial')
add('SGDT','EU–Singapore Digital Trade Agreement','SGEU','A2026-02-01','eusing0','','digital')
register('DEPA','Digital Economy Partnership Agreement','regional','Digital rules recorded separately from goods preferences.','depa0')
phased('DEPA',dict(NZ='2021-01-07',SG='2021-01-07',CL='2021-11-23',KR='2024-05-03'),[],'depa0','digital',lambda a,b:[] if 'KR' in (a,b) else seq('S2020-06-12','depa0'))
for member,dt,ref in [('MY','2025-10-26','urt0'),('KH','2025-10-26','urt0'),('BD','2026-02-09','ur2'),('TW','2026-02-12','ur3'),('ID','2026-02-19','ur4 icn0')]:
    add('RT'+member,'US reciprocal trade · '+N[member]['name'],'US'+member,'S'+dt,ref,'Signature only. Framework coverage and legal status require a separate check.','framework')
for member in ('TH','VN'):
    add('FR'+member,'US reciprocal trade framework · '+N[member]['name'],'US'+member,'F2025-10-26','urt0','','framework')
# Additional milestones do not create new operative pairs.
context=[]
def mark(t,k,actors,event,refs):
    context.append(dict(date=t,family=str(k),actors=actors,event=event,sources=refs.split()))
mark('2019-04-15','TTIP','EU US','Negotiating directives declared obsolete after talks had ended.','euus0')
mark('2019-02-05','CACL','CA CL','Modernisation entered into force.','caft0')
mark('2021-09-16',498,'CN','Request to join CPTPP.','wga0')
mark('2021-09-22',498,'TW','Request to join CPTPP.','wga0')
mark('2022-03-03',964,'MM','Secretariat lists Myanmar. Application with partners varies.','rit0 RM rmm21')
mark('2023',964,'VN MM','Viet Nam issued a retrospective tariff amendment covering eligible Myanmar imports from 4 March 2022.','myavt0')
mark('2023-07-16',498,'GB','UK accession protocol signed. The UK remains outside the fixed cohort.','U0')
for t,m in I['cohorts']['UK'].items():mark(t,498,'GB '+m,'UK accession applied with this cohort, outside the 48-node calculations.','U0 UX U8 CA')
mark('2025-04-21',376,'AS AU NZ','Second Protocol began to apply in stages. Existing routes retained.','inidgov0 ausft0')
mark('2024-09',498,'ID','Formal request to join CPTPP reported in September.','idcpt0')
mark('2025-07-29',498,'PH','Request to join CPTPP.','cptwg0')
mark('2025-10-26',374,'AS TL','Timor-Leste joined ASEAN. Separate accession procedures govern AFTA and external agreements.','ahk0 timor10')
mark('2025-10-28',392,'AS CN','ASEAN–China FTA 3.0 upgrade protocol signed.','mala2')
mark('2026-09-21',964,'BD CL HK LK','Accession working group approved. No admission imputed.','rcepwg0 rcepwg1')
mark('2026-11-14','DEFA','AS','ASEAN Digital Economy Framework Agreement signed. No tariff link added.','D1 D2')
mark('2026-11-27',498,'ID PH','CPTPP accession working groups opened. UAE outside roster.','HN hn260 cptwg1')
mark('2026-12-01',392,'AS CN','First application of 3.0 upgrade reported by China. No uniform dates inferred.','mala1 mala0')
mark('2026-12-14',852,'EU NU','Niue deposited accession. Provisional application is scheduled for 24 December, after the cutoff.','euPac0')
mark('2024-05',438,'NZ CL','Ministerial contact on the Pacific Alliance track.','panews0')
mark('2025-03-30',702,'JP CN KR','Ministers reaffirmed support for trilateral negotiations. No new formal round assumed.','jpchi0')
mark('2016-09',853,'FJ','Fiji contested contemporary accounts of withdrawal. Participation is distinguished from making an offer.','afpn0 eaft0')
context.sort(key=lambda c:c['date'])

def last(track,cut):
    rows=[s for dt,s,refs in track["events"] if interval(dt)[1]<=cut]
    return rows[-1] if rows else None

def ledger(cut):
    for one_id,other_id in combinations(nodes,2):
        tracks=route.get(pair(one_id,other_id),{})
        obs=[(k,r["scope"],last(r,cut)) for k,r in tracks.items() if last(r,cut)]
        base=[k for k,sc,s in obs if sc in ("core","partial") and s in ("A","V","J")]
        mediated=[k for k,sc,s in obs if sc=="mediated" and s in ("A","V","J")]
        interrupted=[k for k,sc,s in obs if sc in ("core","partial") and s in ("H","D","W")]
        yield dict(date=cut,a=one_id,b=other_id,recorded=bool(obs),operating=len(base),
                   direct_ids=" ".join(base),mediated_ids=" ".join(mediated),
                   interruptions=" ".join(interrupted),states=" ".join(k+"="+s for k,sc,s in obs))

def verify():
    assert len(inst)==239 and len(N)==48
    assert all(ref in src for v in list(inst.values())+context for ref in v["sources"])
    assert all(ref in src for records in route.values() for r in records.values() for d,s,refs in r["events"] for ref in refs)
    first,final=list(ledger(start)),list(ledger(end))
    assert len(first)==len(final)==1128
    for series,active,multiple in [(first,219,27),(final,288,129)]:
        assert sum(r["operating"]>0 for r in series)==active
        assert sum(r["operating"]>=2 for r in series)==multiple
    assert all("1097" not in row["direct_ids"].split() for row in first+final)
    assert last(route["CNMM"]["964"],end)=="A" and last(route["JPMM"]["964"],end)=="Q"
    assert last(route["INNZ"]["596"],end)=="D" and last(route["INNZ"]["NZIN2"],end)=="A"
    assert last(route["CAUS"]["NAF"],"2020-07-01")=="X"
    assert last(route["CAUS"]["USM"],"2020-07-01")=="A"
    assert last(route["EUNU"]["852"],end)=="B"
    assert last(route["AUNR"]["853"],end)=="S"
    assert last(route["AUPW"]["853"],end)=="C"
    assert last(route["AUFJ"]["853"],end)=="W"
    assert last(route["AUCK"]["853"],end)=="A"

if __name__=="__main__":
    verify()
    out=[row for t in dates for row in ledger(t)]
    for cut in dates:
        rows=[r["operating"] for r in out if r["date"]==cut]
        print(cut, "covered",sum(n>0 for n in rows),"multiple",sum(n>1 for n in rows),"paths",sum(rows))
    if len(sys.argv)>1:
        directory=Path(sys.argv[1])
        directory.mkdir(parents=True,exist_ok=True)
        with (directory/"panel.csv").open("x",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=out[0])
            w.writeheader()
            w.writerows(out)
        with (directory/"ledger.json").open("x",encoding="utf-8") as f:
            json.dump(dict(actors=R,stages=stages,instruments=inst,sources=src,tracks=route,milestones=context),f,ensure_ascii=False,indent=1)
