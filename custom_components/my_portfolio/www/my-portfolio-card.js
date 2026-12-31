/* HA-MyPortfolio Premium b41. No third-party scripts or client-side credentials. */
(() => {
  "use strict";
  const VERSION = "2026.12.0b41";
  // Reference sessions copied from HA-MarketInsights, exchange_calendars 4.13.4, 2026–2027.
  const US_SESSIONS = [[29456070,29456460],[29460390,29460780],[29461830,29462220],[29463270,29463660],[29464710,29465100],[29466150,29466540],[29470470,29470860],[29471910,29472300],[29473350,29473740],[29474790,29475180],[29476230,29476620],[29481990,29482380],[29483430,29483820],[29484870,29485260],[29486310,29486700],[29490630,29491020],[29492070,29492460],[29493510,29493900],[29494950,29495340],[29496390,29496780],[29500710,29501100],[29502150,29502540],[29503590,29503980],[29505030,29505420],[29506470,29506860],[29510790,29511180],[29512230,29512620],[29513670,29514060],[29515110,29515500],[29516550,29516940],[29522310,29522700],[29523750,29524140],[29525190,29525580],[29526630,29527020],[29530950,29531340],[29532390,29532780],[29533830,29534220],[29535270,29535660],[29536710,29537100],[29541030,29541420],[29542470,29542860],[29543910,29544300],[29545350,29545740],[29546790,29547180],[29551050,29551440],[29552490,29552880],[29553930,29554320],[29555370,29555760],[29556810,29557200],[29561130,29561520],[29562570,29562960],[29564010,29564400],[29565450,29565840],[29566890,29567280],[29571210,29571600],[29572650,29573040],[29574090,29574480],[29575530,29575920],[29576970,29577360],[29581290,29581680],[29582730,29583120],[29584170,29584560],[29585610,29586000],[29591370,29591760],[29592810,29593200],[29594250,29594640],[29595690,29596080],[29597130,29597520],[29601450,29601840],[29602890,29603280],[29604330,29604720],[29605770,29606160],[29607210,29607600],[29611530,29611920],[29612970,29613360],[29614410,29614800],[29615850,29616240],[29617290,29617680],[29621610,29622000],[29623050,29623440],[29624490,29624880],[29625930,29626320],[29627370,29627760],[29631690,29632080],[29633130,29633520],[29634570,29634960],[29636010,29636400],[29637450,29637840],[29641770,29642160],[29643210,29643600],[29644650,29645040],[29646090,29646480],[29647530,29647920],[29651850,29652240],[29653290,29653680],[29654730,29655120],[29656170,29656560],[29657610,29658000],[29663370,29663760],[29664810,29665200],[29666250,29666640],[29667690,29668080],[29672010,29672400],[29673450,29673840],[29674890,29675280],[29676330,29676720],[29677770,29678160],[29682090,29682480],[29683530,29683920],[29684970,29685360],[29686410,29686800],[29687850,29688240],[29692170,29692560],[29693610,29694000],[29695050,29695440],[29696490,29696880],[29702250,29702640],[29703690,29704080],[29705130,29705520],[29706570,29706960],[29708010,29708400],[29712330,29712720],[29713770,29714160],[29715210,29715600],[29716650,29717040],[29722410,29722800],[29723850,29724240],[29725290,29725680],[29726730,29727120],[29728170,29728560],[29732490,29732880],[29733930,29734320],[29735370,29735760],[29736810,29737200],[29738250,29738640],[29742570,29742960],[29744010,29744400],[29745450,29745840],[29746890,29747280],[29748330,29748720],[29752650,29753040],[29754090,29754480],[29755530,29755920],[29756970,29757360],[29758410,29758800],[29762730,29763120],[29764170,29764560],[29765610,29766000],[29767050,29767440],[29768490,29768880],[29772810,29773200],[29774250,29774640],[29775690,29776080],[29777130,29777520],[29778570,29778960],[29782890,29783280],[29784330,29784720],[29785770,29786160],[29787210,29787600],[29788650,29789040],[29792970,29793360],[29794410,29794800],[29795850,29796240],[29797290,29797680],[29798730,29799120],[29803050,29803440],[29804490,29804880],[29805930,29806320],[29807370,29807760],[29808810,29809200],[29814570,29814960],[29816010,29816400],[29817450,29817840],[29818890,29819280],[29823210,29823600],[29824650,29825040],[29826090,29826480],[29827530,29827920],[29828970,29829360],[29833290,29833680],[29834730,29835120],[29836170,29836560],[29837610,29838000],[29839050,29839440],[29843370,29843760],[29844810,29845200],[29846250,29846640],[29847690,29848080],[29849130,29849520],[29853450,29853840],[29854890,29855280],[29856330,29856720],[29857770,29858160],[29859210,29859600],[29863530,29863920],[29864970,29865360],[29866410,29866800],[29867850,29868240],[29869290,29869680],[29873610,29874000],[29875050,29875440],[29876490,29876880],[29877930,29878320],[29879370,29879760],[29883690,29884080],[29885130,29885520],[29886570,29886960],[29888010,29888400],[29889450,29889840],[29893830,29894220],[29895270,29895660],[29896710,29897100],[29898150,29898540],[29899590,29899980],[29903910,29904300],[29905350,29905740],[29906790,29907180],[29908230,29908620],[29909670,29910060],[29913990,29914380],[29915430,29915820],[29916870,29917260],[29918310,29918700],[29919750,29920140],[29924070,29924460],[29925510,29925900],[29926950,29927340],[29929830,29930040],[29934150,29934540],[29935590,29935980],[29937030,29937420],[29938470,29938860],[29939910,29940300],[29944230,29944620],[29945670,29946060],[29947110,29947500],[29948550,29948940],[29949990,29950380],[29954310,29954700],[29955750,29956140],[29957190,29957580],[29958630,29959020],[29960070,29960460],[29964390,29964780],[29965830,29966220],[29967270,29967660],[29968710,29968920],[29974470,29974860],[29975910,29976300],[29977350,29977740],[29978790,29979180],[29984550,29984940],[29985990,29986380],[29987430,29987820],[29988870,29989260],[29990310,29990700],[29994630,29995020],[29996070,29996460],[29997510,29997900],[29998950,29999340],[30000390,30000780],[30006150,30006540],[30007590,30007980],[30009030,30009420],[30010470,30010860],[30014790,30015180],[30016230,30016620],[30017670,30018060],[30019110,30019500],[30020550,30020940],[30024870,30025260],[30026310,30026700],[30027750,30028140],[30029190,30029580],[30030630,30031020],[30034950,30035340],[30036390,30036780],[30037830,30038220],[30039270,30039660],[30040710,30041100],[30046470,30046860],[30047910,30048300],[30049350,30049740],[30050790,30051180],[30055110,30055500],[30056550,30056940],[30057990,30058380],[30059430,30059820],[30060870,30061260],[30065190,30065580],[30066630,30067020],[30068070,30068460],[30069510,30069900],[30070950,30071340],[30075270,30075660],[30076710,30077100],[30078150,30078540],[30079590,30079980],[30081030,30081420],[30085290,30085680],[30086730,30087120],[30088170,30088560],[30089610,30090000],[30091050,30091440],[30095370,30095760],[30096810,30097200],[30098250,30098640],[30099690,30100080],[30105450,30105840],[30106890,30107280],[30108330,30108720],[30109770,30110160],[30111210,30111600],[30115530,30115920],[30116970,30117360],[30118410,30118800],[30119850,30120240],[30121290,30121680],[30125610,30126000],[30127050,30127440],[30128490,30128880],[30129930,30130320],[30131370,30131760],[30135690,30136080],[30137130,30137520],[30138570,30138960],[30140010,30140400],[30141450,30141840],[30145770,30146160],[30147210,30147600],[30148650,30149040],[30150090,30150480],[30151530,30151920],[30155850,30156240],[30157290,30157680],[30158730,30159120],[30160170,30160560],[30161610,30162000],[30165930,30166320],[30167370,30167760],[30168810,30169200],[30170250,30170640],[30171690,30172080],[30176010,30176400],[30177450,30177840],[30178890,30179280],[30180330,30180720],[30181770,30182160],[30186090,30186480],[30187530,30187920],[30188970,30189360],[30190410,30190800],[30191850,30192240],[30197610,30198000],[30199050,30199440],[30200490,30200880],[30201930,30202320],[30206250,30206640],[30207690,30208080],[30209130,30209520],[30210570,30210960],[30212010,30212400],[30216330,30216720],[30217770,30218160],[30219210,30219600],[30220650,30221040],[30226410,30226800],[30227850,30228240],[30229290,30229680],[30230730,30231120],[30232170,30232560],[30236490,30236880],[30237930,30238320],[30239370,30239760],[30240810,30241200],[30242250,30242640],[30248010,30248400],[30249450,30249840],[30250890,30251280],[30252330,30252720],[30256650,30257040],[30258090,30258480],[30259530,30259920],[30260970,30261360],[30262410,30262800],[30266730,30267120],[30268170,30268560],[30269610,30270000],[30271050,30271440],[30272490,30272880],[30276810,30277200],[30278250,30278640],[30279690,30280080],[30281130,30281520],[30282570,30282960],[30286890,30287280],[30288330,30288720],[30289770,30290160],[30291210,30291600],[30292650,30293040],[30296970,30297360],[30298410,30298800],[30299850,30300240],[30301290,30301680],[30302730,30303120],[30307050,30307440],[30308490,30308880],[30309930,30310320],[30311370,30311760],[30312810,30313200],[30317130,30317520],[30318570,30318960],[30320010,30320400],[30321450,30321840],[30322890,30323280],[30327210,30327600],[30328650,30329040],[30330090,30330480],[30331530,30331920],[30332970,30333360],[30338730,30339120],[30340170,30340560],[30341610,30342000],[30343050,30343440],[30347370,30347760],[30348810,30349200],[30350250,30350640],[30351690,30352080],[30353130,30353520],[30357450,30357840],[30358890,30359280],[30360330,30360720],[30361770,30362160],[30363210,30363600],[30367530,30367920],[30368970,30369360],[30370410,30370800],[30371850,30372240],[30373290,30373680],[30377610,30378000],[30379050,30379440],[30380490,30380880],[30381930,30382320],[30383370,30383760],[30387690,30388080],[30389130,30389520],[30390570,30390960],[30392010,30392400],[30393450,30393840],[30397770,30398160],[30399210,30399600],[30400650,30401040],[30402090,30402480],[30403530,30403920],[30407850,30408240],[30409290,30409680],[30410730,30411120],[30412170,30412560],[30413610,30414000],[30417930,30418320],[30419370,30419760],[30420810,30421200],[30422250,30422640],[30423690,30424080],[30428070,30428460],[30429510,30429900],[30430950,30431340],[30432390,30432780],[30433830,30434220],[30438150,30438540],[30439590,30439980],[30441030,30441420],[30442470,30442860],[30443910,30444300],[30448230,30448620],[30449670,30450060],[30451110,30451500],[30453990,30454200],[30458310,30458700],[30459750,30460140],[30461190,30461580],[30462630,30463020],[30464070,30464460],[30468390,30468780],[30469830,30470220],[30471270,30471660],[30472710,30473100],[30474150,30474540],[30478470,30478860],[30479910,30480300],[30481350,30481740],[30482790,30483180],[30484230,30484620],[30488550,30488940],[30489990,30490380],[30491430,30491820],[30492870,30493260],[30498630,30499020],[30500070,30500460],[30501510,30501900],[30502950,30503340],[30504390,30504780]];
  const PERIODS = ["24H","7D","30D","90D","YTD","1Y","ALL"];
  const ASSET_PERIODS = {"24H":24,"7D":168,"30D":720,"1Y":8760};
  const I18N = {
    sv: {totalResult:"Totalt resultat",unrealizedHoldings:"Orealiserat (innehav)",fxReference:"Historisk referenskurs, ej verifierad faktisk växlingskurs",tradeCoverage:"Tillgänglig handelshistorik · periodtäckning ej verifierad",basisLatest:"Anskaffningspris inkl. avgifter",change:"Värdeförändring",priceChange:"Kursförändring",shortHistory:"Ofullständig periodhistorik",coverage:"Observerad period",basis:"Genomsnittligt anskaffningspris",invested:"Anskaffningsvärde",pnl:"Orealiserat",buy:"Köp",sell:"Sälj",scope:"Revolut X · observerat innehav",total:"Portföljvärde",partial:"Värderat delbelopp", cash:"Likvida medel",holdings:"Innehav",performance:"Avkastning",pending:"Bokföring ej verifierad",last:"Saldouppdatering",next:"Nästa manuella uppdatering",ready:"Tillgänglig",refresh:"Uppdatera saldo",loading:"Hämtar portfölj…",error:"Portföljdata kunde inte hämtas",retry:"Försök igen",stale:"Inaktuella saldon",fresh:"Saldo synkroniserat",inactive:"Synk avstängd",unavailable:"Saknas",price:"Kurs",value:"Värde",quantity:"Antal",share:"Andel",risk:"Risk",score:"Market Score",analysis:"Marknadssignal",quote:"Källa",fx:"Valutakurs",closed:"Stängd marknad",small:"Små innehav",allocation:"Fördelning",transactions:"Transaktioner",observed:"Importerade observationer",booked:"Bokförda händelser",revisions:"Ändrade observationer",history:"Portföljutveckling",historyNote:"Observerade värderingar med senast kända innehav. Inte avkastning; historik samlas från installation.",waiting:"Inväntar fler verifierade kurspunkter",marketHistory:"Kursutveckling",marketUnavailable:"Ingen tillgänglig kurshistorik för denna tillgång",noHoldings:"Inga innehav rapporterade",noBalance:"Inväntar saldosynk",unpriced:"Kurs saknas",unmapped:"Tillgång ej kopplad",ambiguous:"Tvetydig kurskälla",staleQuote:"För gammal kurs",missingFx:"Valutakurs saknas",showLow:"Visa små innehav",hideLow:"Dölj små innehav",manualFail:"Saldo kunde inte uppdateras",cashType:"Kontanter",cryptoType:"Krypto",admin:"Kortet kräver HA-administratör",cap:"Nettoinsatt",realized:"Realiserat",unrealized:"Orealiserat",day:"Idag",current:"Marknadsvärde, ej verifierad avkastning",notBooked:"Importkö – observationer kräver granskning"},
    en: {totalResult:"Total result",unrealizedHoldings:"Unrealized (holdings)",fxReference:"Historical reference rate, not verified execution rate",tradeCoverage:"Available trading history · period coverage unverified",basisLatest:"Cost per unit incl. fees",change:"Value change",priceChange:"Price change",shortHistory:"Incomplete period history",coverage:"Observed period",basis:"Average acquisition price",invested:"Cost basis",pnl:"Unrealized",buy:"Buy",sell:"Sell",scope:"Revolut X · observed holdings",total:"Portfolio value",partial:"Priced subtotal",cash:"Available cash balance",holdings:"Holdings",performance:"Return",pending:"Journal not verified",last:"Balance updated",next:"Next manual refresh",ready:"Available",refresh:"Refresh balance",loading:"Loading portfolio…",error:"Could not load portfolio data",retry:"Try again",stale:"Stale balances",fresh:"Balance synchronized",inactive:"Sync disabled",unavailable:"Unavailable",price:"Price",value:"Value",quantity:"Quantity",share:"Weight",risk:"Risk",score:"Market Score",analysis:"Market signal",quote:"Source",fx:"Exchange rate",closed:"Market closed",small:"Small holdings",allocation:"Allocation",transactions:"Transactions",observed:"Imported observations",booked:"Booked events",revisions:"Evidence revisions",history:"Portfolio history",historyNote:"Observed values using last known holdings. Not returns; history starts with installation.",waiting:"Waiting for more verified observations",marketHistory:"Price history",marketUnavailable:"No price history available for this asset",noHoldings:"No holdings reported",noBalance:"Waiting for balance sync",unpriced:"Price unavailable",unmapped:"Unmapped asset",ambiguous:"Ambiguous quote",staleQuote:"Stale quote",missingFx:"FX unavailable",showLow:"Show small holdings",hideLow:"Hide small holdings",manualFail:"Balance refresh failed",cashType:"Cash",cryptoType:"Crypto",admin:"Card requires a HA administrator",cap:"Net invested",realized:"Realized",unrealized:"Unrealized",day:"Today",current:"Market value, not verified returns",notBooked:"Inbox – observations require review"}
  };
  const PALETTE = ["#4ed9a2","#61a5fa","#a58cf5","#f8b86b","#ee8aa3","#69c9cf"];
  const SYM = {BTC:"₿",ETH:"Ξ",SOL:"≋",ZKJ:"Z",DOGE:"Ð",PEPE:"P",XRP:"X",ADA:"A",SEK:"kr",USD:"$"};
  const esc = v => String(v ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const numeric = v => v!==null && v!==undefined && v!=="" && Number.isFinite(Number(v));
  const POS="#48dfa0",NEG="#f06674",NEUTRAL="#a2afbf";
  function validPoints(points) {
    return (Array.isArray(points)?points:[]).filter(x=>numeric(x.v)&&Number.isFinite(Date.parse(x.t)))
      .map(x=>({t:Date.parse(x.t),v:Number(x.v),basis:numeric(x.basis)?Number(x.basis):null,missing:JSON.stringify(x.missing||[])})).sort((a,b)=>a.t-b.t);
  }
  function precision(value,kind){
    if(kind==="equity")return 2;
    if(kind==="cash")return 4;
    const a=Math.abs(Number(value));
    return a>=1?2:a>=0.01?4:8;
  }
  function graph(points, locale, currency, maxGap, timeline=null, labels={},kind="equity",instrument="",hidden=new Set(),daily=false,portfolioBasis=false) {
    const p=validPoints(points);
    if(p.length<2 || p[0].t===p.at(-1).t) return "";
    const first=p[0].t,last=p.at(-1),lo=Math.min(...p.map(x=>x.v)),hi=Math.max(...p.map(x=>x.v));
    const steps=(timeline||[]).filter(e=>Number.isFinite(Date.parse(e.at))).map(e=>({
      t:Date.parse(e.at),kind:e.kind,
      incl:numeric(e.average?.[currency])?Number(e.average[currency]):null,
      excl:numeric(e.average_ex_fees?.[currency])?Number(e.average_ex_fees[currency]):null
    })).sort((a,b)=>a.t-b.t);
    const domainEnd=daily&&timeline!==null?last.t+86400000:last.t;
    const refAt=t=>{let ref=null;for(const e of steps){if(e.t>t)break;ref=e;}return ref;};
    const keys=["incl","excl"].filter(k=>!hidden.has(k));
    const refs=[refAt(first),...steps.filter(e=>e.t>first&&e.t<domainEnd)]
      .flatMap(e=>keys.map(k=>e?.[k])).filter(numeric);
    const portfolioRefs=portfolioBasis?p.map(v=>v.basis).filter(numeric):[];
    const minVal=Math.min(lo,...refs,...portfolioRefs),maxVal=Math.max(hi,...refs,...portfolioRefs);
    const pad=Math.max((maxVal-minVal)*.08, Math.abs(maxVal)*.0001, .000000001); const min=minVal-pad,max=maxVal+pad;
    // Only known US exchanges and the bounded reference calendar can use trading time.
    const supported=kind==="equity" && /^equity:(XNAS|XNYS):/.test(instrument)
      && first>=Date.UTC(2026,0,1) && last.t<Date.UTC(2028,0,1);
    const windows=supported?US_SESSIONS.map(([a,b])=>[a*60000,b*60000]):[];
    const near=t=>windows.some(([a,b])=>t>=a-maxGap&&t<=b+maxGap);
    const coords=[0],compressed=[];
    for(let i=1;i<p.length;i++){
      const a=p[i-1].t,b=p[i].t,delta=b-a;
      let width=delta;
      if(supported && delta>maxGap && near(a) && near(b)){
        const regular=windows.reduce((sum,[start,end])=>sum+Math.max(0,Math.min(end,b)-Math.max(start,a)),0);
        const closed=delta-regular;
        if(closed>0){width=regular+Math.min(closed,maxGap);compressed.push({from:a,to:b,missing:regular>maxGap});}
      }
      coords.push(coords.at(-1)+width);
    }
    const position=t=>{
      if(daily&&t>last.t)return coords.at(-1)+(t-last.t);
      let lo=0,hi=p.length-1;
      while(lo+1<hi){const m=(lo+hi)>>1;if(p[m].t<=t)lo=m;else hi=m;}
      const a=p[lo],b=p[hi];
      if(t<=a.t)return coords[lo];if(t>=b.t)return coords[hi];
      return coords[lo]+(coords[hi]-coords[lo])*(t-a.t)/(b.t-a.t);
    };
    const span=(coords.at(-1)+(domainEnd-last.t))||1;
    const x=t=>8+position(t)/span*584, y=v=>9+(max-v)/(max-min)*123;
    const xy=(t,v)=>x(t).toFixed(2)+" "+y(v).toFixed(2);
    const line=(a,b,color)=>`<path d="M${xy(a.t,a.v)} L${xy(b.t,b.v)}" fill="none" stroke="${color}" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linecap="round"/>`;
    const periodColor=last.v>p[0].v?POS:last.v<p[0].v?NEG:NEUTRAL;
    // Visibility affects only drawing and scaling, never gain/loss semantics.
    const color=(v,ref)=>{
      if(!numeric(ref?.incl))return NEUTRAL;
      if(v>ref.incl)return POS;
      if(v===ref.incl)return NEUTRAL;
      return numeric(ref.excl)&&v>=ref.excl?"#ffad42":NEG;
    };
    let paths="";
    for(let i=1;i<p.length;i++){
      const a=p[i-1],b=p[i];
      if(b.missing!==a.missing||b.t<=a.t||b.t-a.t>maxGap)continue;
      if(timeline===null){paths+=line(a,b,portfolioBasis?POS:periodColor);continue;}
      // Geometric line splits only, never added observed points or inferred trades.
      const cuts=[a.t,...steps.filter(e=>e.t>a.t&&e.t<b.t).map(e=>e.t),b.t];
      const interp=t=>({t,v:a.v+(b.v-a.v)*(t-a.t)/(b.t-a.t)});
      for(let j=1;j<cuts.length;j++){
        const l=interp(cuts[j-1]),r=interp(cuts[j]),ref=refAt(l.t);
        const crossings=[...new Set([ref?.incl,ref?.excl])].filter(v=>numeric(v)&&v>Math.min(l.v,r.v)&&v<Math.max(l.v,r.v))
          .map(v=>({t:l.t+(r.t-l.t)*(v-l.v)/(r.v-l.v),v})).sort((a,b)=>a.t-b.t);
        let start=l;
        for(const end of [...crossings,r]){
          paths+=line(start,end,color((start.v+end.v)/2,ref));
          start=end;
        }
      }
    }
    let references="",markers="";
    if(portfolioBasis)for(let i=1;i<p.length;i++){
      const a=p[i-1],b=p[i];
      if(numeric(a.basis)&&numeric(b.basis)&&b.t>a.t&&b.t-a.t<=maxGap&&a.missing===b.missing)
        references+=`<path data-portfolio-basis="true" d="M${xy(a.t,a.basis)} L${xy(b.t,b.basis)}" stroke="#60baff" stroke-dasharray="5 4" stroke-width="1.5" vector-effect="non-scaling-stroke" fill="none"/>`;
    }
    const boundaries=[first,...steps.filter(e=>e.t>first&&e.t<domainEnd).map(e=>e.t),domainEnd];
    for(let i=1;i<boundaries.length;i++){
      const a=boundaries[i-1],b=boundaries[i],ref=refAt(a);
      for(const key of keys){
        const v=ref?.[key];
        if(!numeric(v)||b<=a)continue;
        const incl=key==="incl";
        references+=`<path data-basis="${key}" d="M${xy(a,v)} L${xy(b,v)}" stroke="${incl?"#f5f8ff":"#60baff"}" stroke-dasharray="${incl?"6 4":"1 4"}" stroke-linecap="round" stroke-width="1.5" vector-effect="non-scaling-stroke" fill="none" opacity=".9"/>`;
      }
    }
    const money=new Intl.NumberFormat(locale,{style:"currency",currency,maximumFractionDigits:precision(Math.min(Math.abs(lo),Math.abs(hi)),kind)});
    for(const e of steps.filter(e=>e.t>=first&&e.t<=last.t)){
      if(!["buy","sell"].includes(e.kind))continue;
      markers+=`<g><line x1="${x(e.t)}" x2="${x(e.t)}" y1="9" y2="132" stroke="${e.kind==="buy"?POS:NEG}" opacity=".5" stroke-dasharray="2 4"/><text x="${x(e.t)}" y="12" font-size="9" text-anchor="middle" fill="${e.kind==="buy"?POS:NEG}">${e.kind==="buy"?(labels.buy==="Köp"?"K":"B"):"S"}</text><title>${esc((labels[e.kind]||e.kind)+" · "+(daily?new Date(e.t).toLocaleDateString(locale,{timeZone:"UTC"}):new Date(e.t).toLocaleString(locale)))}</title></g>`;
    }
    const pointColor=v=>timeline===null?(portfolioBasis?POS:periodColor):color(v.v,refAt(v.t));
    const axis=[38,79,120].map(ypos=>{const value=max-(ypos-9)*(max-min)/123;return `<span>${esc(money.format(value))}</span>`;}).join("");
    const breaks=compressed.map(g=>`<line x1="${x(g.from)}" x2="${x(g.from)}" y1="9" y2="132" stroke="${NEUTRAL}" opacity=".35" stroke-dasharray="1 4"><title>${esc((g.missing?(locale.startsWith("sv")?"Handelspaus och saknade observationer":"Market break and missing observations"):(locale.startsWith("sv")?"Komprimerad handelspaus":"Compressed market break"))+" · "+new Date(g.from).toLocaleString(locale)+" – "+new Date(g.to).toLocaleString(locale))}</title></line>`).join("");
    const timeNote=compressed.length?(locale.startsWith("sv")?"Handelstid · planerad referenskalender 2026–2027; luckor under handel visas. SEK-kurser är sparade observationer.":"Trading time · planned reference calendar 2026–2027; missing trading observations remain gaps. Values are recorded observations."):"";
    return `<div class="chart"><div class="chart-plot"><div class="chart-axis" aria-hidden="true">${axis}</div><svg viewBox="0 0 600 145" preserveAspectRatio="none" role="img" aria-label="${esc(money.format(lo)+" – "+money.format(hi))}">
      <path d="M8 38H592 M8 79H592 M8 120H592" stroke="currentColor" opacity=".12" stroke-dasharray="3 5"/>
      ${breaks}${references}${paths}${markers}
      ${p.map(v=>`<circle cx="${x(v.t).toFixed(2)}" cy="${y(v.v).toFixed(2)}" r="1.25" fill="${pointColor(v)}"><title>${esc((daily?new Date(v.t).toLocaleDateString(locale,{timeZone:"UTC"}):new Date(v.t).toLocaleString(locale))+" · "+money.format(v.v))}</title></circle>`).join("")}
      <circle cx="${x(last.t)}" cy="${y(last.v)}" r="3" fill="${pointColor(last)}"/></svg></div>
      <div class="chart-labels"><span>${esc(new Date(first).toLocaleDateString(locale,daily?{timeZone:"UTC"}:undefined))}</span><span>${esc(money.format(lo))} – ${esc(money.format(hi))}</span><span>${esc(new Date(last.t).toLocaleDateString(locale,daily?{timeZone:"UTC"}:undefined))}</span></div>${timeNote?`<div class="note">${esc(timeNote)}</div>`:""}</div>`;
  }
  class MyPortfolioCard extends HTMLElement {
    constructor() {
      super(); this.attachShadow({mode:"open"}); this._period="7D"; this._historyGroup="holdings"; this._assetPeriod="7D";
      this._currency="SEK"; this._expanded=null; this._showSmall=false; this._showAllocation=true; this._showTransactions=false; this._showCash=false;
      this._showPortfolioHistory=false;
      this._filter="all";this._accountFilter="all";
      this._revxOpen=false;this._revxPreview=null;this._revxReviewed=false;this._revxBusy=false;this._revxMessage="";
      this._flowOpen=false;this._flowDrafts=new Map();this._flowMessage="";this._flowBusy=false;
      this._importTab=null;this._yahooOpen=false;this._yahooReviewed=false;this._yahooDirty=false;this._yahooMappings={};this._yahooPreview=null;this._yahooBusy=false;this._yahooError="";this._importsOpen=false;this._referenceOpen=false;this._referenceDrafts=new Map();this._referenceBusy=false;this._referenceMessage="";this._csvReading=false;this._csvOpen=false;this._csvFiles=[];this._csvNames=[];this._csvPreview=null;this._csvReviewed=false;this._csvBusy=false;this._csvMessage="";this._csvTimezone="Europe/Stockholm";this._revxCsvTotal="";this._revxCsvPlan=null;this._nordnetMappings={};this._revolutMappings={};this._instrumentDraft=null;this._legacyComparison=null;this._legacySimulation=null;
      this._txPage=null;this._txBusy=false;this._txOffset=0;this._txFilter="all";this._txRequest=0;
      this._hiddenBasis=new Map();
      this._priceDraft=new Map();this._priceMessage="";this._historyQuality="auto";
      this._feeDrafts=new Map();this._feeBusy=false;this._feeMessage="";
      this._assetCharts=new Map(); this._request=0; this._historyRequest=0; this._loading=false;
      this._history=null; this._lastLoad=0; this._data=null; this._error=null; this._manualError=false;
      this.shadowRoot.addEventListener("click", e=>this._click(e));
      this.shadowRoot.addEventListener("change",e=>this._change(e));
      this.shadowRoot.addEventListener("input",e=>{if(e.target.dataset.price)return this._priceInput(e.target);if(e.target.dataset.fee)return this._feeDrafts.set(e.target.dataset.fee,e.target.value);this._flowInput(e);this._referenceInput(e);});
    }
    static getStubConfig(){return {type:"custom:my-portfolio-card"};}
    static getConfigElement(){return document.createElement("my-portfolio-card-editor");}
    getCardSize(){return 8;}
    setConfig(config) {
      this._config=config||{}; this._currency=config.currency==="USD"?"USD":"SEK";
      this._render(); if(this.isConnected && this._hass) this._load();
    }
    set hass(hass) {
      const was=this._hass; this._hass=hass;
      if(!was && this.isConnected) this._load();
    }
    connectedCallback() {
      if(!this._timer) this._timer=setInterval(()=>{if(this._hass && !this._loading && !this.shadowRoot.activeElement?.dataset?.price && !this.shadowRoot.activeElement?.dataset?.fee) this._load();},60000);
      if(this._hass && !this._loading && !this.shadowRoot.activeElement?.dataset?.price && !this.shadowRoot.activeElement?.dataset?.fee) this._load(); else this._render();
    }
    disconnectedCallback() {clearInterval(this._timer); this._timer=null; this._request++; this._historyRequest++; this._loading=false;}
    get _lang(){return (this._config?.language||this._hass?.language||"en").startsWith("sv")?"sv":"en";}
    get _t(){return I18N[this._lang];}
    get _locale(){return this._lang==="sv"?"sv-SE":"en-US";}
    _amount(v,d=2){return numeric(v)?new Intl.NumberFormat(this._locale,{maximumFractionDigits:d}).format(Number(v)):"—";}
    _money(v,kind="equity"){return numeric(v)?new Intl.NumberFormat(this._locale,{style:"currency",currency:this._currency,minimumFractionDigits:2,maximumFractionDigits:precision(v,kind)}).format(Number(v)):"—";}
    _periodChange(points,period,asset=false,kind="equity"){
      const p=validPoints(points);
      if(p.length<2||p[0].t===p.at(-1).t)return "";
      const first=p[0],last=p.at(-1),diff=last.v-first.v,pct=first.v>0?diff/first.v*100:null;
      const days={"24H":1,"7D":7,"30D":30,"90D":90,"1Y":365};
      const now=Date.now(),start=days[period]?now-days[period]*86400000:period==="YTD"?new Date(new Date(now).getFullYear(),0,1).getTime():null;
      const incomplete=start!==null&&(first.t>start+3600000||last.t<start);
      const signed=v=>(v>0?"+":"")+(v<0?"−":"")+this._money(Math.abs(v),kind);
      return `<div class="period-change"><b class="${diff>0?"gain":diff<0?"loss":""}">${esc(signed(diff))}${pct===null?"":" ("+esc((pct>0?"+":"")+this._amount(pct,2))+" %)"}</b><small>${esc(asset?this._t.priceChange:this._t.change)} · ${esc(this._date(new Date(first.t).toISOString()))} – ${esc(this._date(new Date(last.t).toISOString()))}${incomplete?" · "+esc(asset&&kind==="equity"?this._t.tradeCoverage:this._t.shortHistory):""}</small></div>`;
    }
    _date(v){return v&&Number.isFinite(Date.parse(v))?new Date(v).toLocaleString(this._locale,{month:"short",day:"numeric",hour:"2-digit",minute:"2-digit"}):"—";}
    async _load() {
      if(!this._hass||this._loading||!this.isConnected)return;
      if(this._hass.user && this._hass.user.is_admin===false){this._error=this._t.admin;this._render();return;}
      this._loading=true; this._error=null;
      const n=++this._request;
      if(!this._data)this._render();
      try{
        const data=await this._hass.callApi("GET","my_portfolio?view=dashboard");
        if(n!==this._request||!this.isConnected)return;
        if(!data?.totals||!Array.isArray(data.holdings))throw Error("Invalid response");
        if(this._yahooPreview)this._yahooDirty=true;
        this._data=data; this._lastLoad=Date.now();
        if(this._expanded&&!data.holdings.some(r=>(r.key||r.symbol)===this._expanded))this._expanded=null;
        this._loadHistory();this._loadAsset();if(this._showTransactions)this._loadTx(this._txOffset);
      }catch(e){if(n===this._request){this._error=this._t.error;this._data=null;}}
      finally{if(n===this._request){this._loading=false;this._render();}}
    }
    async _loadHistory(){
      if(!this._hass||!this.isConnected)return;
      const n=++this._historyRequest, p=this._period,c=this._currency,g=this._historyGroup;
      try{
        const d=await this._hass.callApi("GET",`my_portfolio?view=valuation_history&period=${p}&currency=${c}&group=${g}`);
        if(n===this._historyRequest&&this.isConnected){this._history=d;this._render();}
      }catch(e){if(n===this._historyRequest){this._history=null;this._render();}}
    }
    async _loadAsset(){
      const r=this._data?.holdings.find(x=>(x.key||x.symbol)===this._expanded);
      if(!r?.instrument_id || !this._hass)return;
      const c=this._currency, p=this._assetPeriod, key=r.instrument_id+":"+c+":"+p;
      const old=this._assetCharts.get(key);
      if(old && (old.loading || Date.now()-old.at<300000))return;
      this._assetCharts.set(key,{loading:true,at:Date.now()});this._render();
      let points=[];
      try{
        const d=await this._hass.callApi("GET",`market_insights/local_history?instrument_id=${encodeURIComponent(r.instrument_id)}&currency=${c}&hours=${ASSET_PERIODS[p]}`);
        points=Array.isArray(d.points)?d.points:[];
      }catch(e){}
      if(validPoints(points).length>=2 || r.kind!=="equity"){
        this._assetCharts.set(key,{at:Date.now(),points});
      }else{
        try{
          const d=await this._hass.callApi("GET",`market_insights/myportfolio_sources?instrument_id=${encodeURIComponent(r.instrument_id)}`);
          const h=d.history;
          if(d.instrument_id!==r.instrument_id || !["available","source_unavailable_or_stale"].includes(d.status) || h?.status!=="available" || h.source!=="easy_stock_local_cache" || h.identity_status!=="user_confirmed_unverified" || h.timeframe!=="1d" || h.timestamp_kind!=="exchange_date" || !["USD","SEK"].includes(h.currency) || !Array.isArray(h.points))throw new Error("Unavailable daily history");
          const start=Date.now()-ASSET_PERIODS[p]*3600000;
          const daily=h.points.filter(x=>typeof x.date==="string" && /^\d{4}-\d{2}-\d{2}$/.test(x.date) && numeric(x.close) && Number(x.close)>0)
            .map(x=>({t:x.date+"T00:00:00Z",v:x.close})).filter(x=>Date.parse(x.t)>=start && Date.parse(x.t)<=Date.now());
          this._assetCharts.set(key,{at:Date.now(),points:daily,daily:true,currency:h.currency,timezone:h.timezone,adjustment:h.adjustment_status});
        }catch(e){this._assetCharts.set(key,{at:Date.now(),points});}
      }
      if(this.isConnected)this._render();
    }
    async _manual(){
      if(this._manualPending||!this._data?.status?.manual_balance_available)return;
      this._manualPending=true; this._manualError=false;this._render();
      try{
        const result=await this._hass.callApi("POST","my_portfolio",{action:"revx_refresh_balance",data:{}});
        if(!result.started||result.status?.last_error)this._manualError=true;
      }catch(e){this._manualError=true;}
      finally{this._manualPending=false;await this._load();this._render();}
    }
    _click(e){
      const b=e.target.closest?.("[data-act]");if(!b||b.disabled)return;
      const action=b.dataset.act, v=b.dataset.value;
      if(action==="currency"&&["SEK","USD"].includes(v)){this._currency=v;this._history=null;this._loadHistory();this._loadAsset();}
      if(action==="historygroup"&&["all","equity","crypto"].includes(v)){this._historyGroup=v;this._history=null;this._loadHistory();}
      if(action==="portfoliohistory")this._showPortfolioHistory=!this._showPortfolioHistory;
      if(action==="period"&&PERIODS.includes(v)){this._period=v;this._history=null;this._loadHistory();}
      if(action==="assetperiod"&&ASSET_PERIODS[v]){this._assetPeriod=v;this._loadAsset();}
      if(action==="holding"){this._expanded=this._expanded===v?null:v;this._loadAsset();}
      if(action==="basis"&&["incl","excl"].includes(v)){
        const key=b.dataset.key;
        const hidden=this._hiddenBasis.get(key)||new Set();
        if(hidden.has(v))hidden.delete(v);else hidden.add(v);
        this._hiddenBasis.set(key,hidden);
      }
      if(action==="coverage")this._showCoverage=!this._showCoverage;
      if(action==="quality")this._historyQuality=v;
      if(action==="priceedit"){
        const rule=this._data.holdings.find(r=>r.key===v)?.rule||{};
        if(!this._priceDraft.has(v))this._priceDraft.set(v,{sensor:rule.sensor||"",price:rule.manual?.price||"",currency:rule.manual?.currency||this._currency});
        this._priceEdit=this._priceEdit===v?null:v;this._priceMessage="";}
      if(action==="pricesave")this._savePrice(v);
      if(action==="feesave")this._saveTradeFee(v);
      if(action==="small")this._showSmall=!this._showSmall;
      if(action==="allocation")this._showAllocation=!this._showAllocation;
      if(action==="cashsection")this._showCash=!this._showCash;
      if(action==="transactions"){this._showTransactions=!this._showTransactions;if(this._showTransactions)this._loadTx(0);}
      if(action==="importtab"&&["flows","references","revx","csv","yahoo"].includes(v)){
        this._importTab=this._importTab===v?null:v;
        this._flowOpen=this._importTab==="flows";this._referenceOpen=this._importTab==="references";
        this._revxOpen=this._importTab==="revx";this._csvOpen=this._importTab==="csv";
        this._yahooOpen=this._importTab==="yahoo";
        if(this._yahooOpen&&!this._yahooPreview)this._previewYahoo();
      }
      if(action==="yahoopreview")this._previewYahoo();
      if(action==="yahoodownload")this._downloadYahoo();
      if(action==="imports")this._importsOpen=!this._importsOpen;
      if(action==="references")this._referenceOpen=!this._referenceOpen;
      if(action==="referenceconfirm")this._confirmReference(v);
      if(action==="txfilter"&&!this._txBusy){this._txFilter=v;this._txPage=null;this._loadTx(0);}
      if(action==="csvremove"&&!this._csvBusy&&!this._csvReading){this._csvFiles.splice(Number(v),1);this._csvNames.splice(Number(v),1);this._resetCsv();}
      if(action==="csvclear"&&!this._csvBusy&&!this._csvReading){this._csvFiles=[];this._csvNames=[];this._resetCsv();}
      if(action==="txpage")this._loadTx(Number(v));
      if(action==="csv")this._csvOpen=!this._csvOpen;
      if(action==="csvpreview")this._reviewCsv(false);
      if(action==="csvcommit")this._reviewCsv(true);
      if(action==="revxcsvplan")this._reviewRevxCsv(false);
      if(action==="revxcsvcommit")this._reviewRevxCsv(true);
      if(action==="legacycompare")this._compareLegacy();
      if(action==="legacysimulate")this._simulateLegacy();
      if(action==="instrumentstart"&&!this._csvBusy&&(this._csvPreview?.unresolved||[]).includes(v)){
        this._instrumentDraft={ticker:v,name:v,mic:"",isin:"",candidates:null,entity:"",reviewed:false,message:""};
      }
      if(action==="nordnetinstrument"&&!this._csvBusy&&this._csvPreview?.nordnet&&this._csvPreview.choices?.[v]){
        const a=this._csvPreview.choices[v];this._instrumentDraft={mode:"nordnet",id:v,ticker:a.symbol||"",name:a.name,mic:"",isin:v,candidates:null,entity:"",reviewed:false,message:""};
      }
      if(action==="instrumentsearch")this._searchInstrument();
      if(action==="instrumentsave")this._saveInstrument();
      if(action==="instrumentcancel"&&!this._csvBusy)this._instrumentDraft=null;
      if(action==="retry")this._load();
      if(action==="filter"){this._filter=v;this._expanded=null;}
      if(action==="accountfilter"&&["all","revolut","revx","nordnet","legacy","unknown"].includes(v)){this._accountFilter=v;this._expanded=null;}
      if(action==="manual")this._manual();
      if(action==="revx")this._revxOpen=!this._revxOpen;
      if(action==="flows")this._flowOpen=!this._flowOpen;
      if(action==="flowconfirm")this._confirmFlow(v);
      if(action==="revxpreview")this._reviewRevx(false);
      if(action==="revxcommit")this._reviewRevx(true);
      this._render();
    }
    async _change(e){
      const el=e.target;
      if(el.dataset.instrument&&this._instrumentDraft&&!this._csvBusy){
        const d=this._instrumentDraft,field=el.dataset.instrument;
        if(field==="review")d.reviewed=el.checked;
        else if(field==="entity"){d.entity=el.value;d.reviewed=false;}
        else if(["name","mic","isin","ticker"].includes(field)){d[field]=el.value.trim();d.candidates=null;d.entity="";d.reviewed=false;d.message="";}
        this._render();return;
      }
      if(el.dataset.price)return this._priceInput(el);
      if(el.dataset.flow){this._flowInput(e);return;}
      if(el.dataset.yahoo==="review"){this._yahooReviewed=el.checked;this._render();return;}
      if(el.dataset.yahoo){this._yahooReviewed=false;const key=el.dataset.key;this._yahooMappings[key]={...(this._yahooMappings[key]||{}),[el.dataset.yahoo]:el.value};this._yahooDirty=true;this._render();return;}
      if(el.dataset.reference){this._referenceInput(e);return;}
      if(el.dataset.revolut && !this._csvBusy){
        if(el.value)this._revolutMappings[el.dataset.revolut]=el.value;else delete this._revolutMappings[el.dataset.revolut];
        this._csvPreview=null;this._csvReviewed=false;this._reviewCsv(false);return;
      }
      if(el.dataset.nordnet && !this._csvBusy){
        if(el.value)this._nordnetMappings[el.dataset.nordnet]=el.value;
        else delete this._nordnetMappings[el.dataset.nordnet];
        this._csvPreview=null;this._csvReviewed=false;this._reviewCsv(false);return;
      }
      if(el.dataset.csv==="files"){
        const files=Array.from(el.files||[]);if(!files.length||this._csvReading||this._csvBusy)return;
        this._resetCsv();this._csvReading=true;this._render();
        try{
          if(files.length>6||files.reduce((n,f)=>n+f.size,0)>512*1024)throw Error();
          const contents=await Promise.all(files.map(async f=>{
            if(!f.arrayBuffer)return f.text();
            const b=new Uint8Array(await f.arrayBuffer());
            const encoding=b[0]===255&&b[1]===254?"utf-16le":b[0]===254&&b[1]===255?"utf-16be":"utf-8";
            return new TextDecoder(encoding,{fatal:true}).decode(b);
          }));
          const texts=[...this._csvFiles],names=[...this._csvNames];
          contents.forEach((v,i)=>{if(!texts.includes(v)){texts.push(v);names.push(files[i].name);}});
          if(texts.length>6||new TextEncoder().encode(JSON.stringify(texts)).length>480*1024)throw Error();
          this._csvFiles=texts;this._csvNames=names;
        }catch(e){this._csvMessage=this._lang==="sv"?"Max 6 CSV-filer och 480 KiB sammanlagd JSON-data. Befintliga filer behålls.":"Max 6 CSV files and 480 KiB combined JSON data. Existing files retained.";}
        finally{this._csvReading=false;this._render();}return;
      }
      if(el.dataset.csv==="tz"){this._csvTimezone=el.value;this._legacyComparison=null;this._legacySimulation=null;this._csvPreview=null;this._revxCsvPlan=null;this._csvReviewed=false;this._render();return;}
      if(el.dataset.csv==="revxtotal"){this._revxCsvTotal=el.value.trim().replace(",",".");this._revxCsvPlan=null;this._csvReviewed=false;this._render();return;}
      if(el.dataset.csv==="review"){this._csvReviewed=el.checked;this._render();return;}
      if(el.dataset.revx==="review"){this._revxReviewed=el.checked;this._render();return;}
    }
    _kind(k){return (this._lang==="sv"?{deposit:"Insättning",withdrawal:"Uttag",buy:"Köp",sell:"Sälj",fee:"Avgift",tax:"Skatt",dividend:"Utdelning",fx:"Valutaväxling",transfer:"Överföring",reversal:"Korrigering",principal:"Belopp",matched:"Matchad",new:"Ny"}:{deposit:"Deposit",withdrawal:"Withdrawal",buy:"Buy",sell:"Sell",fee:"Fee",tax:"Tax",dividend:"Dividend",fx:"Currency exchange",transfer:"Transfer",reversal:"Correction",principal:"Amount",matched:"Matched",new:"New"})[k]||k;}
    _errorText(e){
      const msg=e?.body?.error||e?.message||"Invalid request";
      if(this._lang!=="sv")return msg;
      const translated={"Trading account CSV is required (max 500 transactions)":"Aktiekontoutdrag krävs (max 500 transaktioner)","Unrecognized Revolut CSV format":"Okänt Revolut CSV-format","Only one trading account statement per import":"Välj endast ett aktiekontoutdrag per import","Statement omits existing equity history; export complete period":"Utdraget saknar tidigare bokförd aktiehistorik. Exportera hela perioden.","Review required or statement/journal changed":"Granskning krävs eller underlaget har ändrats. Förhandsgranska igen.","Invalid request":"Ogiltig begäran","Historical FX must be positive and observed within four days before the transaction":"Kursen måste vara positiv och observerad inom fyra dagar före transaktionen.","Existing FX evidence differs; explicit correction required":"Befintligt kursunderlag avviker. Korrigering kräver separat granskning.","Historical FX source reference required":"Källhänvisning krävs."};
      Object.assign(translated,{
        "Invalid Nordnet transaction export":"Kontrollera format, SEK-konto, datum och transaktioner i Nordnet-filen.",
        "Select a Nordnet transactions and notes export":"Välj Nordnets transaktioner och notor, inte innehavsfilen.",
        "Nordnet balance mismatch or incomplete history":"Saldo eller antal stämmer inte. Välj hela historiken från nollsaldo.",
        "Unsupported or cancelled Nordnet transaction":"Filen innehåller en makulerad transaktion eller en typ som saknar stöd.",
        "Nordnet price or FX mismatch":"Pris eller växlingskurs stämmer inte med beloppet.",
        "Possible PP and Nordnet overlap":"Möjlig dubbelbokning mellan PP och Nordnet.",
        "Expected bounded CSV files":"För många eller för stora CSV-filer",
        "CSV row limit exceeded":"CSV-filen innehåller för många rader",
        "Malformed trading CSV":"Felaktigt aktiekontoutdrag",
        "Malformed bank CSV":"Felaktigt bankkontoutdrag",
        "Unsupported decimal format":"Decimalformatet stöds inte",
        "Expected positive amount":"Positivt belopp krävs",
        "Unexpected bank timestamp":"Oväntad tid i bankutdraget",
        "Ambiguous bank timestamp":"Tvetydig tid i bankutdraget",
        "Unsupported trading type or currency; no booking":"Transaktionstyp eller valuta stöds inte. Inget bokförs.",
        "Trading timestamp must include timezone":"Aktietransaktionens tid måste innehålla tidszon",
        "Unexpected total amount currency":"Oväntad valuta för totalbeloppet",
        "Invalid ticker or price":"Ogiltig ticker eller kurs",
        "Unexpected security on cash flow":"Oväntat värdepapper i kapitalflödet",
        "Duplicate/indistinguishable statement rows":"Dubbletter eller identiska rader i utdraget",
        "Simultaneous rows require independent review":"Samtidiga transaktioner kräver separat granskning",
        "Unsupported statement timezone":"Tidszonen stöds inte",
        "Multiple equity accounts; explicit mapping required":"Flera aktiekonton kräver separat kontokoppling",
        "Ambiguous cross-source duplicate":"Tvetydig matchning mellan källor",
        "Multiple rows match same journal entry":"Flera rader matchar samma bokförda händelse",
        "Unmatched historical row; import a complete statement and review":"Historisk rad saknar matchning. Importera komplett utdrag och granska.",
        "New ticker requires one verified MarketInsights identity":"Ny ticker kräver en entydig MarketInsights-koppling",
        "Negative position; missing opening balance or unsupported history":"Negativt saldo. Ingående saldo saknas eller historiken stöds inte.",
        "Existing Nordnet FX evidence differs; review required":"Den tidigare sparade Nordnet-kursen skiljer sig från filen. Kontrollera underlaget.",
        "Existing SEK evidence differs; independent review required":"Befintligt SEK-underlag avviker. Separat granskning krävs.",
        "Explicit review required":"Bekräfta granskningen först",
        "No matching Revolut X events":"Inga matchande Revolut X-händelser",
        "Invalid historical FX reference":"Ogiltigt historiskt kursunderlag",
        "Invalid JSON request":"Ogiltig begäran",
        "Journal unavailable or write conflict":"Bokföringen är otillgänglig eller används av annan process"
      });
      return translated[msg]||("Kontrollera underlaget. ("+msg+")");
    }
    _resetCsv(){this._nordnetMappings={};this._revolutMappings={};this._instrumentDraft=null;this._legacyComparison=null;this._legacySimulation=null;this._csvPreview=null;this._csvReviewed=false;this._revxCsvTotal="";this._revxCsvPlan=null;this._csvMessage="";}
    async _loadTx(offset){
      if(this._txBusy||!this._hass)return;
      this._txBusy=true;const n=++this._txRequest;
      try{const p=await this._hass.callApi("GET",`my_portfolio?view=journal_transactions&offset=${Math.max(0,offset)}&filter=${this._txFilter}`);if(n===this._txRequest){this._txPage=p;this._txOffset=p.offset||0;}}
      catch(e){this._txPage=null;}
      finally{this._txBusy=false;this._render();}
    }
    _txList(){
      const p=this._txPage,sv=this._lang==="sv";
      const names=sv?{all:"Alla",equity:"Aktier",fund:"Fonder",crypto:"Krypto",deposit:"Insättningar",withdrawal:"Uttag"}:{all:"All",equity:"Equity",fund:"Funds",crypto:"Crypto",deposit:"Deposits",withdrawal:"Withdrawals"};
      const chips=`<div class="chips txchips">${Object.entries(names).map(([k,v])=>`<button class="chip ${this._txFilter===k?"active":""}" data-act="txfilter" data-value="${k}" aria-pressed="${this._txFilter===k}" ${this._txBusy?"disabled":""}>${v}</button>`).join("")}</div>`;
      if(!p||!Array.isArray(p.rows))return chips+`<p class="note">${esc(this._txBusy?this._t.loading:this._t.error)}</p>`;
      const amount=x=>String(x.amount).replace(".",sv?",":".")+" "+x.asset;
      const rows=p.rows.map(e=>{
        const principal=e.postings.filter(x=>x.role==="principal"),extras=e.postings.filter(x=>x.role!=="principal");
        const net=e.net_received||[],account=e.postings[0]?.account||"";
        return `<div><b>${esc(e.source==="portfolio_performance"&&["deposit","withdrawal"].includes(e.kind)?new Date(e.at).toLocaleDateString(this._locale):this._date(e.at))} · ${esc(this._kind(e.kind))} · ${esc(account.replace(" · reviewed initial history",""))}</b><small>${esc(principal.map(amount).join(" · "))}</small>${net.length?`<small>${sv?"Netto mottaget":"Net received"}: ${esc(net.map(amount).join(" · "))}</small>`:""}${extras.length?`<small>${esc(extras.map(x=>this._kind(x.role)+": "+amount(x)).join(" · "))}</small>`:""}</div>`;
      }).join("");
      return chips+`<div class="event-preview txlist">${rows||`<p class="note">${sv?"Inga matchande händelser":"No matching events"}</p>`}</div><div class="footer"><button class="chip" data-act="txpage" data-value="${Math.max(0,p.offset-50)}" ${p.offset===0||this._txBusy?"disabled":""}>◀</button><span>${p.count? p.offset+1:0}–${Math.min(p.offset+50,p.count)} / ${p.count}</span><button class="chip" data-act="txpage" data-value="${p.offset+50}" ${p.offset+50>=p.count||this._txBusy?"disabled":""}>▶</button></div>`;
    }
    async _reviewCsv(commit){
      if(this._csvBusy||this._csvReading||!this._csvFiles.length||!this._hass||commit&&(!this._csvReviewed||!this._csvPreview||(this._csvPreview.unresolved||[]).length))return;
      this._csvBusy=true;this._legacySimulation=null;this._csvMessage="";this._render();
      try{
        const nordnet=this._isNordnet();
        const revx=this._csvFiles.some(t=>t.replace(/^\uFEFF/,"").startsWith("Symbol,Type,Quantity,Price,Value,Fees,Date"));
        if(revx){
          if(commit)return;
          this._revxCsvPlan=null;
          this._csvPreview=await this._hass.callApi("POST","my_portfolio",{action:"revx_csv_preview",data:{files:this._csvFiles,timezone:this._csvTimezone}});
          return;
        }
        const data={files:this._csvFiles,timezone:nordnet?"Europe/Stockholm":this._csvTimezone,mappings:nordnet?this._nordnetMappings:this._revolutMappings};
        if(commit){data.preview_token=this._csvPreview.preview_token;data.reviewed=true;}
        const result=await this._hass.callApi("POST","my_portfolio",{action:nordnet?(commit?"nordnet_csv_commit":"nordnet_csv_preview"):(commit?"revolut_csv_commit":"revolut_csv_preview"),data});
        if(commit){const retry=result.flow_status==="retry_required"||result.fx_status==="retry_required";
          this._csvMessage=(this._lang==="sv"?"Import klar: ":"Import complete: ")+result.new_count+" / "+result.matched_count+(retry?(this._lang==="sv"?" · Kursunderlag kunde inte sparas. Förhandsgranska och bekräfta samma filer igen.":" · FX evidence could not be saved. Preview and confirm the same files again."):"");
          this._csvPreview=null;if(!retry){this._csvFiles=[];this._csvNames=[];}await this._load();}
        else this._csvPreview=result;
      }catch(e){this._csvPreview=null;this._csvMessage=(this._lang==="sv"?"Import stoppad: ":"Import blocked: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._csvReviewed=false;this._render();}
    }
    async _compareLegacy(){
      if(this._csvBusy||this._csvReading||!this._csvFiles.length||!this._hass)return;
      this._csvBusy=true;this._legacyComparison=null;this._legacySimulation=null;this._csvMessage="";this._render();
      try{
        this._legacyComparison=await this._hass.callApi("POST","my_portfolio",{action:"legacy_compare",data:{files:this._csvFiles,broker:this._isNordnet()?"nordnet":"revolut",timezone:this._csvTimezone}});
      }catch(e){this._csvMessage=(this._lang==="sv"?"Jämförelsen stoppades: ":"Comparison stopped: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._render();}
    }
    async _simulateLegacy(){
      if(this._csvBusy||this._csvReading||!this._csvFiles.length||!this._hass||this._legacyComparison?.broker!=="revolut")return;
      this._csvBusy=true;this._legacySimulation=null;this._csvMessage="";this._render();
      try{
        this._legacySimulation=await this._hass.callApi("POST","my_portfolio",{action:"legacy_simulate",data:{files:this._csvFiles,timezone:this._csvTimezone}});
      }catch(e){this._csvMessage=(this._lang==="sv"?"Simuleringen stoppades: ":"Simulation stopped: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._render();}
    }
    _legacySimulationPanel(){
      const p=this._legacySimulation,sv=this._lang==="sv";
      if(!p)return "";
      const names=sv?{one_legacy_account_required:"Exakt ett tidigare PP-konto krävs",legacy_matches_incomplete:"Alla tidigare händelser kunde inte matchas entydigt",statement_rows_not_booked:"Filrader återstår att granska eller bokföra separat",ambiguous_or_duplicate:"Tvetydighet eller dubblett kräver granskning",fx_store_unavailable:"Valutaunderlaget kunde inte läsas",fx_evidence_invalid:"Valutaunderlaget innehåller ogiltiga värden",fx_changed_during_simulation:"Valutaunderlaget ändrades under simuleringen – kör igen",reversal_requires_review:"Reversering kräver särskild granskning",booked_rows_other_account:"Bokförda filrader hör inte entydigt till kontot",unsupported_account_history:"Kontot har händelser som kräver separat granskning",future_account_event:"Kontot innehåller en framtida händelse",fx_identity_conflict:"Motstridigt valutaunderlag för ny händelse",fx_reference_incompatible:"En historisk valutakurs passar inte den föreslagna tiden",cost_basis_changed:"Anskaffningsvärdet ändras",cost_basis_unavailable:"Anskaffningsvärde kan inte beräknas komplett",fee_excluded_basis_changed:"Anskaffningsvärdet exklusive avgifter ändras eller saknas",balance_changed:"Saldo eller antal ändras",negative_intermediate_balance:"Negativt saldo eller antal uppstår i tidsordningen",simultaneous_events_require_review:"Samtidiga händelser kräver granskning av ordningen",fee_provenance_requires_review:"Avgiftsuppdelningen kommer från PP och behöver granskas",bank_evidence_conflict:"Bankunderlag avviker från sparat flöde",bank_evidence_requires_review:"Sparat flöde saknar jämförbar bankmatchning",fx_alias_and_atomicity_not_implemented:"Säker koppling av valutaunderlag är inte implementerad",replacement_not_implemented:"Ersättning är inte implementerad"}:{one_legacy_account_required:"Exactly one legacy PP account required",legacy_matches_incomplete:"Legacy events are not uniquely matched",statement_rows_not_booked:"Statement rows need separate review or booking",ambiguous_or_duplicate:"Ambiguous or duplicate events require review",fx_store_unavailable:"FX evidence could not be read",fx_evidence_invalid:"FX evidence contains invalid values",fx_changed_during_simulation:"FX evidence changed during simulation – retry",reversal_requires_review:"Reversal requires review",booked_rows_other_account:"Booked statement rows do not belong uniquely to this account",unsupported_account_history:"Account has events requiring separate review",future_account_event:"Account contains a future event",fx_identity_conflict:"Conflicting evidence for new event",fx_reference_incompatible:"Historical FX does not fit the proposed time",cost_basis_changed:"Cost basis changes",cost_basis_unavailable:"Complete cost basis unavailable",fee_excluded_basis_changed:"Cost basis excluding fees changes or is unavailable",balance_changed:"Cash or quantity changes",negative_intermediate_balance:"Cash or quantity becomes negative in chronological order",simultaneous_events_require_review:"Simultaneous events require ordering review",fee_provenance_requires_review:"Fee breakdown comes from PP and requires review",bank_evidence_conflict:"Bank evidence differs from stored flow",bank_evidence_requires_review:"Stored flow lacks comparable bank evidence",fx_alias_and_atomicity_not_implemented:"Safe FX evidence linkage is not implemented",replacement_not_implemented:"Replacement is not implemented"};
      const display=v=>numeric(v)?this._amount(v,8):"—";
      const byCurrency=o=>["SEK","USD"].map(c=>c+": "+display(o?.[c])).join(" · ");
      return `<div class="import-panel"><b>${sv?"Simulerad ersättning":"Simulated replacement"}</b><p class="note">${sv?"Endast beräkning i minnet, inte en mäklaravstämning. Inget bokförs eller ersätts. Befintliga konto- och instrument-ID behålls här och FX-kopplingen antas bara i simuleringen. Resultatet måste köras om när underlaget ändras.":"In-memory calculation only, not a broker reconciliation. Nothing is booked or replaced. Existing account and asset IDs are retained here and FX linkage is hypothetical. Rerun if inputs change."}</p>
        ${p.simulated?`<p class="note">${esc(p.account)} · ${sv?"Saldo och antal:":"Cash and quantities:"} ${p.balances_unchanged?(sv?"oförändrade i simuleringen":"unchanged in simulation"):(sv?"ändras":"change")}</p>
        <div class="event-preview">${(p.changes||[]).map(r=>`<div><b>${esc(this._kind(r.kind))} ${esc(r.symbol||"")} · ${esc(r.net_amount+" "+r.currency)}</b><small>${esc(this._date(r.old_at))} → ${esc(this._date(r.broker_at))}${r.fee_from_pp&&Number(r.fee_from_pp)>0?esc(" · "+(sv?"PP-avgift, ej verifierad: ":"PP fee, not verified: ")+r.fee_from_pp+" USD"):""}</small></div>`).join("")}</div>
        ${(p.bases||[]).map(b=>`<p class="note"><b>${esc(b.symbol)}</b> · ${sv?"Anskaffningsvärde före:":"Cost basis before:"} ${esc(byCurrency(b.before?.costs))} → ${sv?"efter:":"after:"} ${esc(byCurrency(b.after?.costs))}<br>${sv?"Snitt exklusive avgift före:":"Average excluding fee before:"} ${esc(byCurrency(b.before?.excluding_fees))} → ${sv?"efter:":"after:"} ${esc(byCurrency(b.after?.excluding_fees))}</p>`).join("")}`:""}
        <p class="note">${sv?"Kvar att lösa:":"Outstanding:"} ${(p.blockers||[]).map(x=>esc(names[x]||x)).join(" · ")}</p></div>`;
    }
    _legacyComparisonPanel(){
      const p=this._legacyComparison,sv=this._lang==="sv";
      if(!p)return "";
      const names=sv?{candidate:"Möjlig matchning",ambiguous:"Tvetydig",conflict:"Redan bokförd eller konflikt",unmatched:"Saknas i filen",unsupported:"Kan inte jämföras"}:{candidate:"Possible match",ambiguous:"Ambiguous",conflict:"Already booked or conflict",unmatched:"Missing from file",unsupported:"Cannot compare"};
      return `<div class="import-panel"><b>${sv?"Jämförelse med tidigare PP-händelser":"Compare with previous PP events"}</b>
        <p class="note">${sv?"Skrivskyddad jämförelse. Kandidater är inte verifierade matchningar. Konton, identitet, avgifter, saldo och valutaunderlag behöver granskas innan historik kan ersättas. En ny händelse får en ny identitet och befintligt valutaunderlag måste då hanteras särskilt.":"Read-only comparison. Candidates are not verified matches. Accounts, identity, fees, balances and FX evidence require review before replacing history. A new event has a new identity, so existing FX evidence requires special handling."}</p>
        <p class="note">${esc(Object.entries(names).map(([k,v])=>v+": "+(p.counts?.[k]||0)).join(" · "))} · ${sv?"Filrader utan PP-kandidat":"Statement rows without PP candidate"}: ${esc(p.broker_unmatched)}</p>
        <div class="event-preview">${(p.rows||[]).map(r=>`<div><b>${esc(r.account)} · ${esc(this._date(r.at))} · ${esc(this._kind(r.kind))} ${esc(r.symbol||"")} · ${esc(names[r.status]||r.status)}</b><small>${esc(r.amount===null?"—":r.amount+" "+r.currency)}${r.quantity?esc(" · "+r.quantity):""}${r.broker_at?esc(" · "+(sv?"Filrad ":"Statement ")+this._date(r.broker_at)):""}${r.broker_symbol?esc(" · "+(sv?"Filens instrument: ":"Statement security: ")+r.broker_symbol+(r.broker_name?" · "+r.broker_name:"")+(r.broker_isin?" · "+r.broker_isin:"")):""}${r.separate_fee?esc(" · "+(sv?"PP-avgift: ":"PP fee: ")+r.pp_fee+" "+r.currency):""}${r.status==="candidate"?esc(" · "+(r.fees_match===null?(sv?"Avgift kan inte jämföras":"Fee cannot be compared"):r.fees_match?(sv?"Avgift matchar":"Fee matches"):(sv?"Avgift avviker":"Fee differs"))):""}${r.fx_evidence?esc(" · "+(sv?"Sparad marknads-FX: ":"Stored market FX: ")+(r.fx_evidence.market_reference?(sv?"finns":"present"):(sv?"saknas":"missing"))+" · "+(sv?"Sparat kapitalflöde: ":"Stored external flow: ")+(r.fx_evidence.external_flow?(sv?"finns":"present"):(sv?"saknas":"missing"))):esc(" · "+(sv?"FX-underlag kunde inte läsas":"FX evidence unavailable"))}${r.candidates>1?esc(" · "+r.candidates+" "+(sv?"kandidater":"candidates")):""}</small>${r.fx_evidence?.external?.sek_amount?`<small>${esc((sv?"Befintligt kapitalflöde: ":"Existing external flow: ")+r.fx_evidence.external.sek_amount+" SEK · "+(r.fx_evidence.external.method||""))}</small>`:""}${r.fx_evidence?.market?.rate?`<small>${esc((sv?"Befintlig marknads-FX: ":"Existing market FX: ")+r.fx_evidence.market.rate+" · "+(r.fx_evidence.market.observed_at||"")+" · "+(r.fx_evidence.market.source||""))}</small>`:""}${r.bank_match?`<small>${esc((sv?"Bankmatchning: ":"Bank match: ")+r.bank_match.sek_amount+" SEK · "+(r.bank_match.reference||"")+(r.bank_matches_existing===null?"":r.bank_matches_existing?(sv?" · stämmer med sparat flöde":" · matches stored flow"):(sv?" · avviker från sparat flöde":" · differs from stored flow")))}</small>`:""}</div>`).join("")}</div>${(p.file_rows||[]).length?`<p class="note">${sv?"Övriga filrader (inte ett förslag att bokföra)":"Other statement rows (not a booking proposal)"}</p><div class="event-preview">${p.file_rows.map(r=>`<div><b>${esc(this._date(r.at))} · ${esc(this._kind(r.kind))} ${esc(r.symbol||"")} · ${esc((sv?{booked:"Redan bokförd",not_found:"Ingen rad med samma referens funnen",reversed:"Reversering finns – granska",ambiguous:"Tvetydig",conflict:"Konflikt"}:{booked:"Already booked",not_found:"No row with the same reference found",reversed:"Reversal exists – review",ambiguous:"Ambiguous",conflict:"Conflict"})[r.status]||r.status)}</b><small>${esc(r.amount+" "+r.currency)}${r.quantity?esc(" · "+r.quantity):""}${r.account?esc(" · "+r.account):""}${r.pp_candidate?esc(sv?" · även PP-kandidat – kräver granskning":" · also PP candidate – review required"):""}</small></div>`).join("")}</div>`:""}</div>`;
    }
    _instrumentInPreview(d){return d?.mode==="nordnet"?!!(this._csvPreview?.nordnet&&this._csvPreview.choices?.[d.id]):(this._csvPreview?.unresolved||[]).includes(d?.ticker);}
    _instrumentMetadata(){
      const d=this._instrumentDraft;
      if(!d||(d.mode==="nordnet"&&d.isin!==d.id)||!/^[-A-Za-z0-9.]{1,40}$/.test(d.ticker)||!/^[A-Z0-9]{4}$/.test(d.mic)||!d.name||d.name.length>120||d.isin&&!/^[A-Z]{2}[A-Z0-9]{9}[0-9]$/.test(d.isin))return null;
      return {instrument_id:`equity:${d.mic}:${d.ticker}`,kind:"equity",symbol:d.ticker,name:d.name,currency:"USD",exchange_mic:d.mic,isin:d.isin||null,provider_symbol:d.ticker,source:"easy_stock",active:true};
    }
    async _searchInstrument(){
      const d=this._instrumentDraft,item=this._instrumentMetadata();
      if(this._csvBusy||!d||!item||!this._instrumentInPreview(d))return;
      this._csvBusy=true;d.candidates=null;d.entity="";d.reviewed=false;d.message="";this._render();
      try{
        const result=await this._hass.callApi("POST","market_insights/myportfolio_candidates",{instrument:item});
        if(!Array.isArray(result.candidates))throw Error("Invalid candidate response");
        d.candidates=result.candidates;d.searched=JSON.stringify(item);
      }catch(e){d.message=(this._lang==="sv"?"Sökningen misslyckades: ":"Search failed: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._render();}
    }
    async _saveInstrument(){
      const d=this._instrumentDraft,item=this._instrumentMetadata();
      if(this._csvBusy||!d||!item||!d.reviewed||d.searched!==JSON.stringify(item)||!this._instrumentInPreview(d))return;
      const candidate=(d.candidates||[]).find(x=>x.entity_id===d.entity);
      if(!candidate||candidate.quote_status!=="fresh"||candidate.currency?.status!=="matches"||["isin","exchange_mic","instrument_type"].some(k=>candidate[k]?.status==="conflict"))return;
      this._csvBusy=true;d.message="";let registered=false;this._render();
      try{
        const registry=await this._hass.callApi("GET","market_insights/myportfolio_registry");
        if(!Number.isInteger(registry.revision)||!Array.isArray(registry.instruments))throw Error("Invalid registry");
        const existing=registry.instruments.find(x=>x.instrument_id===item.instrument_id);
        if(existing&&Object.keys(item).some(k=>existing[k]!==item[k]))throw Error("Instrument exists with different metadata; review it in MarketInsights");
        let revision=registry.revision;
        if(!existing){
          const saved=await this._hass.callApi("POST","market_insights/myportfolio_registry",{expected_revision:revision,reviewed:true,instrument:item});
          revision=saved.revision;registered=true;
        }
        const source=await this._hass.callApi("GET",`market_insights/myportfolio_sources?instrument_id=${encodeURIComponent(item.instrument_id)}`);
        if(source.registry_revision!==revision||!Number.isInteger(source.binding_revision))throw Error("Registry changed; search and review again");
        if(source.status!=="unbound"){
          if(source.source_entity!==d.entity||source.status!=="available")throw Error("Existing binding requires review in MarketInsights");
        }else{
          await this._hass.callApi("POST","market_insights/myportfolio_sources",{instrument_id:item.instrument_id,entity_id:d.entity,expected_registry_revision:revision,expected_binding_revision:source.binding_revision,reviewed:true});
        }
        if(d.mode==="nordnet")this._nordnetMappings[d.id]=item.instrument_id;else this._revolutMappings[d.ticker]=item.instrument_id;this._instrumentDraft=null;this._csvReviewed=false;this._csvPreview=null;
      }catch(e){
        d.reviewed=false;d.message=(registered?(this._lang==="sv"?"Instrumentet registrerades, men kopplingen blev inte klar. Försök igen: ":"Instrument registered, but binding failed. Retry: "):(this._lang==="sv"?"Kopplingen kunde inte sparas: ":"Could not save binding: "))+this._errorText(e);
      }finally{this._csvBusy=false;this._render();}
      if(!this._instrumentDraft)await this._reviewCsv(false);
    }
    _instrumentPanel(ticker,mode="revolut"){
      const sv=this._lang==="sv",d=this._instrumentDraft;
      if(!d||(mode==="nordnet"?d.mode!=="nordnet"||d.id!==ticker:d.mode==="nordnet"||d.ticker!==ticker))return `<button class="chip" data-act="instrumentstart" data-value="${esc(ticker)}" ${this._csvBusy?"disabled":""}>${sv?"Sök kurskälla":"Find price source"}</button>`;
      const disabled=this._csvBusy?"disabled":"",item=this._instrumentMetadata();
      const options=d.candidates||[];
      const chosen=options.find(x=>x.entity_id===d.entity);
      const usable=chosen?.quote_status==="fresh"&&chosen?.currency?.status==="matches"&&["isin","exchange_mic","instrument_type"].every(k=>chosen[k]?.status!=="conflict");
      const evidence=x=>["currency","isin","exchange_mic","instrument_type"].map(k=>`${k}: ${x[k]?.observed||"—"} (${x[k]?.status||"unverified"})`).join(" · ");
      return `<div class="import-panel"><p class="note">${d.mode==="nordnet"?(sv?"ISIN kommer från Nordnet. Ange ticker och börsens MIC och kontrollera att sensorn avser samma instrument.":"ISIN comes from Nordnet. Enter the ticker and exchange MIC and verify that the sensor represents the same instrument."):(sv?"Ange börsens MIC och kontrollera instrumentet mot din mäklare. CSV-tickern verifierar inte börs eller ISIN.":"Enter the exchange MIC and verify the instrument with your broker. The CSV ticker does not verify exchange or ISIN.")}</p>
        ${d.mode==="nordnet"?`<label class="import-label">Ticker<input data-instrument="ticker" value="${esc(d.ticker)}" ${disabled}></label>`:""}
        <label class="import-label">${sv?"Namn":"Name"}<input data-instrument="name" value="${esc(d.name)}" ${disabled}></label>
        <label class="import-label">${sv?"Börsens MIC (t.ex. XNAS, XNYS)":"Exchange MIC (e.g. XNAS, XNYS)"}<input data-instrument="mic" value="${esc(d.mic)}" ${disabled}></label>
        <label class="import-label">ISIN (${sv?"valfritt":"optional"})<input data-instrument="isin" value="${esc(d.isin)}" ${disabled} ${d.mode==="nordnet"?"readonly":""}></label>
        <button class="chip" data-act="instrumentsearch" ${!item||this._csvBusy?"disabled":""}>${sv?"Sök lokala Easy Stock-sensorer":"Find local Easy Stock sensors"}</button>
        <button class="chip" data-act="instrumentcancel" ${disabled}>${sv?"Avbryt":"Cancel"}</button>
        ${d.candidates?`<label class="import-label">${sv?"Välj sensor":"Select sensor"}<select data-instrument="entity" ${disabled}><option value="">${sv?"Välj sensor":"Select sensor"}</option>${options.map(x=>`<option value="${esc(x.entity_id)}" ${d.entity===x.entity_id?"selected":""}>${esc(x.entity_id)} · ${esc(x.quote_status)}</option>`).join("")}</select></label>${!options.length?`<p class="note">${sv?"Ingen matchande Easy Stock-sensor hittades.":"No matching Easy Stock sensor found."}</p>`:""}`:""}
        ${chosen?`<p class="note">${esc(evidence(chosen))} · ${esc(chosen.timestamp_kind||"")}</p><p class="note">${sv?"Identiteten är inte verifierad av sensorn. Kontrollera alla uppgifter före godkännande.":"Identity is not independently verified by the sensor. Verify all details before confirming."}</p><label class="import-label"><span><input type="checkbox" data-instrument="review" ${d.reviewed?"checked":""} ${disabled}> ${sv?"Jag har kontrollerat instrument, börs och vald sensor":"I checked the instrument, exchange and selected sensor"}</span></label><button class="refresh" data-act="instrumentsave" ${!usable||!d.reviewed||this._csvBusy?"disabled":""}>${sv?"Registrera och koppla":"Register and bind"}</button>`:""}
        ${d.message?`<p class="note">${esc(d.message)}</p>`:""}</div>`;
    }
    _isNordnet(){
      return this._csvFiles.some(t=>/^(Id\tBokföringsdag|Namn\tValuta)/.test(t));
    }
    _nordnetRows(p){
      const sv=this._lang==="sv";
      return Object.entries(p.choices).map(([id,a])=>a.kind==="fund"?`<div class="note">${esc(a.name)} · ${esc(id)} · ${sv?"Fond":"Fund"} · ${esc(a.symbol)}<br>${sv?"Koppla en matchande HA-sensor under Reservkurser efter importen. Kursdatum kan saknas.":"Link a matching HA sensor under Fallback prices after import. The price date may be unavailable."}</div>`:`<label class="import-label">${esc(a.name)} · ${esc(id)}
        <select data-nordnet="${esc(id)}" ${this._csvBusy?"disabled":""}>
        <option value="">${sv?"Ingen kurskoppling":"Unpriced"}</option>
        ${a.options.map(mid=>`<option value="${esc(mid)}" ${this._nordnetMappings[id]===mid?"selected":""}>${esc(mid)}</option>`).join("")}
        </select></label>${a.currency==="USD"?`<button class="chip" data-act="nordnetinstrument" data-value="${esc(id)}" ${this._csvBusy?"disabled":""}>${sv?"Sök kurskälla":"Find price source"}</button>${this._instrumentDraft?.mode==="nordnet"&&this._instrumentDraft.id===id?this._instrumentPanel(id,"nordnet"):""}`:""}`).join("")+`<div class="event-preview">${p.rows.map(r=>`<div>
          <b>${esc(r.date)} · ${esc(this._kind(r.kind))} ${esc(r.ticker)} · ${esc(this._kind(r.status))}</b>
          ${r.isin?`<small>${esc(r.isin)} · ${esc(r.quantity)} × ${esc(r.price)} ${esc(r.currency)} · FX ${esc(r.rate)} · ${esc(r.market_id||(sv?"utan kurs":"unpriced"))}</small>`:""}
          <small>${esc(r.amount)} SEK · ${sv?"varav avgift":"incl. fees"} ${esc(r.fee)} SEK · ${sv?"Saldo":"Balance"} ${esc(r.balance)} SEK</small>
        </div>`).join("")}</div>`;
    }
    async _reviewRevxCsv(commit){
      if(this._csvBusy||!this._hass||!this._csvPreview?.read_only||!this._revxCsvTotal||commit&&(!this._csvReviewed||!this._revxCsvPlan))return;
      this._csvBusy=true;this._csvMessage="";this._render();
      try{
        const data={files:this._csvFiles,timezone:this._csvTimezone,total:this._revxCsvTotal};
        if(commit){data.preview_token=this._revxCsvPlan.preview_token;data.reviewed=true;}
        const result=await this._hass.callApi("POST","my_portfolio",{action:commit?"revx_csv_order_commit":"revx_csv_order_preview",data});
        if(commit){this._csvMessage=(this._lang==="sv"?"Bokförda nya händelser: ":"New journal events: ")+result.new_count;this._revxCsvPlan=null;await this._load();}
        else this._revxCsvPlan=result;
      }catch(e){this._revxCsvPlan=null;this._csvMessage=(this._lang==="sv"?"Import stoppad: ":"Import blocked: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._csvReviewed=false;this._render();}
    }
    _revxCsvReview(){
      const sv=this._lang==="sv",p=this._revxCsvPlan;
      return `<label class="import-label">${sv?"Totalt debiterat USD enligt köpkvitto, inklusive avgift":"Total USD charged per receipt, including fee"}<input data-csv="revxtotal" inputmode="decimal" value="${esc(this._revxCsvTotal)}" ${this._csvBusy?"disabled":""}></label>
        <button class="refresh" data-act="revxcsvplan" ${!this._revxCsvTotal||this._csvBusy?"disabled":""}>${sv?"Kontrollera mot saldo":"Check against balances"}</button>
        ${p?`<p class="note">${esc(p.funding)} SEK · ${esc(p.converted_sek)} SEK → ${esc(p.converted_usd)} USD · ${esc(p.charged_usd)} USD → ${esc(p.quantity)} ${esc(p.symbol)} · ${sv?"anskaffning cirka":"cost about"} ${esc(p.approx_sek_cost)} SEK · ${p.new_count} ${sv?"nya":"new"} · ${p.duplicate_count} ${sv?"redan bokförda":"already booked"}</p>
        <label class="import-label"><span><input type="checkbox" data-csv="review" ${this._csvReviewed?"checked":""}> ${sv?"Jag har kontrollerat insättningen, växlingens riktning och köpbeloppet mot Revolut.":"I checked the deposit, exchange direction and purchase total against Revolut."}</span></label>
        <button class="refresh" data-act="revxcsvcommit" ${!this._csvReviewed||this._csvBusy?"disabled":""}>${sv?"Bokför granskad import":"Book reviewed import"}</button>`:""}`;
    }
    _csvPanel(){
      const sv=this._lang==="sv",p=this._csvPreview;
      return `<div class="section"><button class="section-toggle" data-act="csv" aria-expanded="${this._csvOpen}">Revolut / Nordnet · CSV<span>${this._csvOpen?"⌃":"⌄"}</span></button>
      ${this._csvOpen?`<p class="note">${sv?"Nordnet ISK: välj en komplett transaktionsfil i SEK från nollsaldo, separat från Revolut. Revolut: lägg till aktiekontoutdrag eller Revolut X-utdrag samt tillhörande kontoutdrag. PNL-rapporten bokförs inte på nytt. Endast lokala filer.":"Nordnet: select one complete SEK transaction export from zero balance, separately from Revolut. Revolut: add a trading account or Revolut X statement and related bank statements. PNL reports are not booked again. Local files only."}</p>
      <label class="refresh filepick">${sv?"Lägg till CSV-filer":"Add CSV files"}<input type="file" accept=".csv,text/csv" multiple data-csv="files" ${this._csvBusy||this._csvReading?"disabled":""}></label>
      <div class="note">${this._csvNames.length} ${sv?"valda filer":"selected files"}</div>
      ${this._csvNames.map((name,i)=>`<div class="filerow"><span>${esc(name)}</span><button class="chip" data-act="csvremove" data-value="${i}" ${this._csvBusy||this._csvReading?"disabled":""}>${sv?"Ta bort":"Remove"}</button></div>`).join("")}
      ${this._csvNames.length?`<button class="chip" data-act="csvclear" ${this._csvBusy||this._csvReading?"disabled":""}>${sv?"Rensa alla":"Clear all"}</button>`:""}
      ${this._isNordnet()?"":`<label class="import-label">${sv?"Bankutdragets tidszon":"Bank statement timezone"}<select data-csv="tz"><option value="Europe/Stockholm" ${this._csvTimezone==="Europe/Stockholm"?"selected":""}>Europe/Stockholm</option><option value="UTC" ${this._csvTimezone==="UTC"?"selected":""}>UTC</option></select></label>`}
      <button class="refresh" data-act="csvpreview" ${!this._csvFiles.length||this._csvBusy||this._csvReading?"disabled":""}>${sv?"Förhandsgranska":"Preview"}</button>
      <button class="chip" data-act="legacycompare" ${!this._csvFiles.length||this._csvBusy||this._csvReading?"disabled":""}>${sv?"Jämför tidigare PP-historik":"Compare previous PP history"}</button>
      ${this._legacyComparisonPanel()}
      ${this._legacyComparison?.broker==="revolut"?`<button class="chip" data-act="legacysimulate" ${this._csvBusy?"disabled":""}>${sv?"Simulera ersättning":"Simulate replacement"}</button>`:""}
      ${this._legacySimulationPanel()}
      ${p?.read_only?`<p class="note">${sv?"Revolut X-utdrag: förhandsgranskning. Inget bokförs; valutaväxling och avgifter behöver verifieras.":"Revolut X statement preview. Nothing is booked; currency exchange and fees require verification."}</p><div class="event-preview">${p.rows.map(r=>`<div><b>${esc(this._date(r.at))} · ${esc(r.symbol)} · ${esc(r.type)}</b><small>${esc(r.value.amount+" "+r.value.currency+(r.quantity?" · "+r.quantity+" "+r.symbol:"")+" · "+(sv?"avgift ":"fee ")+r.fee.amount+" "+r.fee.currency)}${r.bank_transfer_match?esc(sv?" · matchande banköverföring":" · matching bank transfer"):""}</small></div>`).join("")}</div>${this._revxCsvReview()}`:p?`<p class="note">${esc(p.account)} · ${p.new_count} ${sv?"nya":"new"} · ${p.matched_count} ${sv?"matchade":"matched"}</p>${p.nordnet?this._nordnetRows(p):`${Object.entries(p.candidates||{}).map(([ticker,options])=>`<label class="import-label">${esc(ticker)} · ${sv?"Kurskoppling krävs för bokföring":"Price mapping required before booking"}<select data-revolut="${esc(ticker)}" ${this._csvBusy?"disabled":""}><option value="">${sv?"Välj koppling":"Choose mapping"}</option>${options.map(mid=>`<option value="${esc(mid)}" ${(this._revolutMappings[ticker]||p.selected_mappings?.[ticker])===mid?"selected":""}>${esc(mid)}</option>`).join("")}</select>${!options.length?`<small>${sv?"Ingen tillgänglig kandidat – registrera och granska instrumentet först.":"No candidate available – register and review the instrument first."}</small>`:""}</label>${(p.unresolved||[]).includes(ticker)?this._instrumentPanel(ticker):""}`).join("")}<div class="event-preview">${p.rows.map(r=>`<div><b>${esc(this._date(r.at))} · ${esc(this._kind(r.kind))} ${esc(r.ticker)} · ${esc(this._kind(r.status))}</b><small>${esc(r.amount+" USD"+(r.quantity?" · "+r.quantity:""))}</small></div>`).join("")}</div>`}
      ${p.nordnet&&p.fx_reference_count?`<p class="note">${sv?"Historisk USD/SEK från Nordnet-utdraget används som avrundad referens vid omräkning.":"Historical USD/SEK from the Nordnet statement is used as a rounded conversion reference."}</p>`:""}
      ${p.flow_matches.map(f=>`<div class="note">${esc(f.usd_amount+" USD ↔ "+f.sek_amount+" SEK · "+f.reference)}</div>`).join("")}
      <label class="import-label"><span><input type="checkbox" data-csv="review" ${this._csvReviewed?"checked":""}> ${p.nordnet?(sv?"Jag har kontrollerat saldo, avgifter och kurskopplingar. Kontot finns inte redan via PP. Datum saknar klockslag. Kurskopplingar låses vid bokföring.":"I checked balances, fees and mappings. This account is not already in PP. Dates have no execution times. Mappings are fixed after booking."):sv?"Jag bekräftar rätt konto, komplett historik, matchningar och att Total Amount är faktiskt debiterat/krediterat belopp inklusive avgifter. Avgiftsspecifikation saknas för nya rader.":"I confirm the account, complete history, matches and that Total Amount is actual cash movement including fees. Fee breakdown is absent for new rows."}</span></label>
      <button class="refresh" data-act="csvcommit" ${!this._csvReviewed||this._csvBusy||(p.unresolved||[]).length?"disabled":""}>${sv?"Bokför granskad import":"Book reviewed import"}</button>`:""}
      ${this._csvMessage?`<p class="note">${esc(this._csvMessage)}</p>`:""}`:""}</div>`;
    }
    _referenceInput(e){
      const el=e.target,key=el.dataset?.referenceKey,field=el.dataset?.reference;
      if(!key||!["rate","observed","source","reviewed"].includes(field))return;
      const d=this._referenceDrafts.get(key)||{};
      d[field]=field==="reviewed"?el.checked:el.value;
      if(field!=="reviewed"&&d.reviewed){d.reviewed=false;const check=Array.from(this.shadowRoot.querySelectorAll?.("[data-reference=reviewed]")||[]).find(x=>x.dataset.referenceKey===key);if(check)check.checked=false;const button=Array.from(this.shadowRoot.querySelectorAll?.("[data-act=referenceconfirm]")||[]).find(x=>x.dataset.value===key);if(button)button.disabled=true;}
      this._referenceDrafts.set(key,d);
      if(field==="reviewed")this._render();
    }
    async _confirmReference(key){
      const d=this._referenceDrafts.get(key)||{};
      if(this._referenceBusy||!d.reviewed||!d.rate||!d.observed||!d.source)return;
      this._referenceBusy=true;this._referenceMessage="";this._render();
      try{
        await this._hass.callApi("POST","my_portfolio",{action:"confirm_historical_reference",data:{at:key,rate:d.rate.replace(",","."),observed_at:d.observed,reference:d.source,reviewed:true}});
        this._referenceDrafts.delete(key);this._referenceMessage=this._lang==="sv"?"Kursunderlag sparat":"Reference saved";await this._load();
      }catch(e){this._referenceMessage=this._errorText(e);}
      finally{this._referenceBusy=false;this._render();}
    }
    _referencePanel(){
      const times=this._data?.missing_reference_times||[],sv=this._lang==="sv";
      if(!times.length&&!this._referenceMessage)return "";
      return `<div class="section"><button class="section-toggle" data-act="references" aria-expanded="${this._referenceOpen}">${sv?"Historisk USD/SEK · saknade köp":"Historical USD/SEK · missing purchases"} · ${times.length}<span>${this._referenceOpen?"⌃":"⌄"}</span></button>${this._referenceOpen?`<p class="note">${sv?"Ange en dokumenterad USD/SEK-referenskurs observerad högst fyra dagar före köpet. Inte dagens kurs eller en faktisk växlingskurs. Samma kurs används för matchande insättning och köp.":"Enter a documented USD/SEK reference observed no more than four days before the purchase. Not today's rate or an executed exchange rate. The same rate applies to matching funding and purchase."}</p>${times.map(key=>{const d=this._referenceDrafts.get(key)||{};const field=(k,label,ph)=>`<label class="import-label">${label}<input type="text" data-reference="${k}" data-reference-key="${esc(key)}" value="${esc(d[k]||"")}" placeholder="${esc(ph)}" ${this._referenceBusy?"disabled":""}></label>`;return `<div class="import-panel"><b>${esc(this._date(key))} · ${esc(key)}</b>${field("rate",sv?"SEK per USD":"SEK per USD","10.1234")}${field("observed",sv?"Observationstid med tidszon":"Observation time with timezone","YYYY-MM-DDTHH:MM:SS+00:00")}${field("source",sv?"Källa och referens":"Source and reference","") }<label class="import-label"><span><input type="checkbox" data-reference="reviewed" data-reference-key="${esc(key)}" ${d.reviewed?"checked":""}> ${sv?"Jag bekräftar källa, kurs och observationstid.":"I confirm the source, rate and observation time."}</span></label><button class="refresh" data-act="referenceconfirm" data-value="${esc(key)}" ${!d.reviewed||this._referenceBusy?"disabled":""}>${sv?"Spara kursunderlag":"Save reference"}</button></div>`;}).join("")}${this._referenceMessage?`<p class="note">${esc(this._referenceMessage)}</p>`:""}`:""}</div>`;
    }
    async _previewYahoo(){
      if(this._yahooBusy||!this._hass)return;
      this._yahooBusy=true;this._yahooReviewed=false;this._yahooError="";this._render();
      try{this._yahooPreview=await this._hass.callApi("POST","my_portfolio",{action:"yahoo_preview",data:{mappings:this._yahooMappings}});this._yahooDirty=false;}
      catch(e){this._yahooPreview=null;this._yahooError=this._errorText(e);}
      finally{this._yahooBusy=false;this._render();}
    }
    _downloadYahoo(){
      const p=this._yahooPreview;if(!p?.complete||!p.csv||this._yahooDirty||!this._yahooReviewed)return;
      const url=URL.createObjectURL(new Blob([p.csv],{type:"text/csv;charset=utf-8"}));
      const a=document.createElement("a");a.href=url;a.download="myportfolio-yahoo.csv";a.click();URL.revokeObjectURL(url);
    }
    _importContent(html){
      if(!html)return "";
      return html.replace(/^<div class="section"><button class="section-toggle"[^>]*>[\s\S]*?<\/button>/, "<div class=\"import-content\">");
    }
    _importTabs(part){
      const sv=this._lang==="sv", flows=this._data?.missing_external_flows||[], refs=this._data?.missing_reference_times||[];
      const items=[];
      if(flows.length||this._flowMessage)items.push(["flows",(sv?"Kapitalflöden":"Cash flows")+" · "+flows.length]);
      if(refs.length||this._referenceMessage)items.push(["references",(sv?"Historisk FX":"Historical FX")+" · "+refs.length]);
      items.push(["revx","Revolut X"],["csv","Revolut / Nordnet"],["yahoo",sv?"Yahoo-export · förhandsversion":"Yahoo export · preview"]);
      const selected=this._importTab;
      const body=selected==="flows"?this._flowPanel():selected==="references"?this._referencePanel():selected==="revx"?this._revxPanel():selected==="csv"?this._csvPanel():selected==="yahoo"?this._yahooPanel():"";
      if(part==="body")return this._importContent(body);
      return `<div class="import-tabs" role="group" aria-label="${sv?"Välj import eller export":"Choose import or export"}">${items.map(([id,label])=>`<button class="chip ${selected===id?"active":""}" data-act="importtab" data-value="${id}" aria-expanded="${selected===id}">${esc(label)}</button>`).join("")}</div>`;
    }
    _yahooPanel(){
      const sv=this._lang==="sv",p=this._yahooPreview;
      const reasons=sv?{symbol_required:"Ange och kontrollera Yahoo-symbol",currency_required:"Ange kursvaluta",unsupported_history:"Historiken innehåller försäljning eller annan händelse som ännu inte stöds",currency_or_postings:"Transaktionens uppdelning kräver granskning",historical_fx_missing:"Dokumenterad historisk valutakurs saknas",symbol_currency_mismatch:"Kryptosymbolens valutadel matchar inte vald valuta",invalid_amounts:"Beloppet kan inte beräknas säkert",balance_mismatch:"Köpen stämmer inte med aktuellt saldo"}:{symbol_required:"Enter and verify Yahoo symbol",currency_required:"Specify quote currency",unsupported_history:"Sales or other history are not yet supported",currency_or_postings:"Transaction legs require review",historical_fx_missing:"Documented historical FX is missing",symbol_currency_mismatch:"Crypto symbol currency does not match selection",invalid_amounts:"Amounts cannot be determined safely",balance_mismatch:"Purchases do not reconcile to balance"};
      return `<div class="section"><button class="section-toggle" data-act="yahoo" aria-expanded="${this._yahooOpen}">${sv?"Export till Yahoo Finance":"Export to Yahoo Finance"}<span>${this._yahooOpen?"⌃":"⌄"}</span></button>${this._yahooOpen?`<p class="note">${sv?"Ange Yahoo-symbol och dess kursvaluta för varje innehav. Bokförda köp kan räknas om med dokumenterad historisk valutareferens. Försäljningar stöds inte. Kursunderlagets källa följer inte med i CSV-filen. Yahoo-formatet, avgifter och uppdateringar är ännu inte verifierade. Testa först i en separat Yahoo-portfölj; uppdatering och dubbelskydd i Yahoo är inte verifierat.":"Enter the Yahoo symbol and its quote currency for each holding. Booked purchases may be converted using documented historical FX. Sales are unsupported. FX provenance is not included in the CSV. Yahoo format, fees and updates are not yet verified. Test in a separate Yahoo portfolio; updates and deduplication in Yahoo are unverified."}</p><button class="refresh" data-act="yahoopreview" ${this._yahooBusy?"disabled":""}>${sv?"Förhandsgranska":"Preview"}</button>${this._yahooError?`<p class="note error">${esc(this._yahooError)}</p>`:""}${p?`${this._yahooDirty?`<p class="note warning">${sv?"Uppgifter har ändrats eller uppdaterats. Förhandsgranska igen.":"Data changed or refreshed. Preview again."}</p>`:""}${!p.broker_reconciled?`<p class="note warning">${sv?"Revolut X-saldo saknas, är gammalt eller stämmer inte med bokföringen. Export spärrad.":"Revolut X balance is missing, stale or not reconciled to the journal. Export blocked."}</p>`:""}${p.items.map(x=>`<div class="import-panel"><b>${esc(x.name)} · ${esc(x.asset)}</b><label class="import-label">Yahoo-symbol<input type="text" data-yahoo="symbol" ${this._yahooBusy?"disabled":""} data-key="${esc(x.key)}" value="${esc(this._yahooMappings[x.key]?.symbol||"")}" maxlength="40"></label><label class="import-label">${sv?"Yahoo-symbolens kursvaluta":"Yahoo symbol quote currency"}<select data-yahoo="currency" ${this._yahooBusy?"disabled":""} data-key="${esc(x.key)}"><option value="">—</option>${["SEK","USD","EUR"].map(c=>`<option value="${c}" ${this._yahooMappings[x.key]?.currency===c?"selected":""}>${c}</option>`).join("")}</select></label>${x.reasons.map(r=>`<div class="note warning">${esc(reasons[r]||r)}</div>`).join("")}${!x.reasons.length?x.lots.map(l=>`<div class="note">${esc(l.date)} · ${esc(l.quantity)} · ${esc(l.price)} ${esc(l.currency)} · ${sv?"avgift":"fee"} ${esc(l.commission)}${l.fx_reference?`<br>${l.market_fx?(sv?"Uppskattning · historisk USD/SEK-referens":"Estimate · historical USD/SEK reference"):(sv?"Valutakurs enligt transaktion":"Transaction exchange rate")}: ${esc(l.fx_reference.rate)} · ${esc(l.fx_reference.observed_at)} · ${esc(l.fx_reference.source)}`:""}</div>`).join(""):""}</div>`).join("")}${p.complete?`<label class="import-label"><span><input type="checkbox" data-yahoo="review" ${this._yahooReviewed?"checked":""}> ${sv?"Jag har granskat symboler, valutor, belopp och eventuella uppskattade referenskurser.":"I reviewed symbols, currencies, amounts, and any estimated reference rates."}</span></label>`:""}<button class="refresh" data-act="yahoodownload" ${!p.complete||this._yahooBusy||this._yahooDirty||!this._yahooReviewed?"disabled":""}>${sv?"Ladda ned CSV":"Download CSV"}</button>`:""}`:""}</div>`;
    }
    _flowInput(e){
      const el=e.target,key=el.dataset?.flowKey,field=el.dataset?.flow;
      if(!key||!["amount","reference","reviewed"].includes(field))return;
      const draft=this._flowDrafts.get(key)||{};
      draft[field]=field==="reviewed"?el.checked:el.value;
      this._flowDrafts.set(key,draft);
      if(field==="reviewed")this._render();
    }
    async _confirmFlow(key){
      const d=this._flowDrafts.get(key)||{};
      if(this._flowBusy||d.reviewed!==true||!d.amount||!d.reference)return;
      this._flowBusy=true;this._flowMessage="";this._render();
      try{
        await this._hass.callApi("POST","my_portfolio",{action:"confirm_external_flow",data:{key,sek_amount:String(d.amount).replace(",","."),reference:d.reference,reviewed:true}});
        this._flowDrafts.delete(key);this._flowMessage=this._lang==="sv"?"Kapitalflödet verifierat":"External flow confirmed";await this._load();
      }catch(e){this._flowMessage=(this._lang==="sv"?"Stoppad: ":"Blocked: ")+this._errorText(e);}
      finally{this._flowBusy=false;this._render();}
    }
    _flowPanel(){
      const flows=this._data?.missing_external_flows||[],sv=this._lang==="sv";
      if(!flows.length&&!this._flowMessage)return "";
      return `<div class="section"><button class="section-toggle" data-act="flows" aria-expanded="${this._flowOpen}">${sv?"Historisk valuta · kapitalflöden":"Historical FX · external flows"} · ${flows.length}<span>${this._flowOpen?"⌃":"⌄"}</span></button>
      ${this._flowOpen?`<p class="note">${sv?"Ange faktiskt SEK-belopp från underlag för motsvarande USD-insättning/uttag. Dagens kurs används inte. Bekräftad evidens låses.":"Enter actual SEK amount evidenced for the matching USD deposit/withdrawal. Current FX is not used. Confirmed evidence is immutable."}</p>
      ${flows.map(f=>{const d=this._flowDrafts.get(f.key)||{};return `<div class="import-panel"><b>${esc(this._date(f.at))} · ${esc(f.amount)} USD · ${esc(this._kind(f.kind))}</b>
      <label class="import-label">${sv?"Verifierat SEK-belopp":"Verified SEK amount"}<input type="text" inputmode="decimal" data-flow="amount" data-flow-key="${esc(f.key)}" value="${esc(d.amount||"")}"></label>
      <label class="import-label">${sv?"Underlag/referens":"Evidence reference"}<input type="text" maxlength="160" data-flow="reference" data-flow-key="${esc(f.key)}" value="${esc(d.reference||"")}"></label>
      <label class="import-label"><span><input type="checkbox" data-flow="reviewed" data-flow-key="${esc(f.key)}" ${d.reviewed?"checked":""}> ${sv?"Jag bekräftar att beloppet tillhör exakt detta kapitalflöde.":"I confirm that this amount belongs to this exact external flow."}</span></label>
      <button class="refresh" data-act="flowconfirm" data-value="${esc(f.key)}" ${!d.reviewed||this._flowBusy?"disabled":""}>${sv?"Bekräfta underlag":"Confirm evidence"}</button></div>`;}).join("")}
      ${this._flowMessage?`<p class="note">${esc(this._flowMessage)}</p>`:""}`:""}</div>`;
    }
    async _reviewRevx(commit){
      if(this._revxBusy||!this._hass||commit&&(!this._revxReviewed||!this._revxPreview))return;
      this._revxBusy=true;this._revxMessage="";this._render();
      try{
        const result=await this._hass.callApi("POST","my_portfolio",{action:commit?"revx_import_commit":"revx_import_preview",data:commit?{preview_token:this._revxPreview.preview_token,reviewed:true}:{}});
        if(commit){this._revxMessage=(this._lang==="sv"?"Bokförda nya händelser: ":"New journal events: ")+result.new_count;this._revxPreview=null;await this._load();}
        else this._revxPreview=result;
      }catch(e){this._revxPreview=null;this._revxMessage=(this._lang==="sv"?"Import stoppad: ":"Import blocked: ")+this._errorText(e);}
      finally{this._revxBusy=false;this._revxReviewed=false;this._render();}
    }
    _revxPanel(){
      const sv=this._lang==="sv",p=this._revxPreview,disabled=this._revxBusy?"disabled":"";
      return `<div class="section"><button class="section-toggle" data-act="revx" aria-expanded="${this._revxOpen}">Revolut X · ${sv?"Transaktionsimport":"Transaction import"}<span>${this._revxOpen?"⌃":"⌄"}</span></button>
      ${this._revxOpen?`<p class="note">${sv?"Granskad import av externa fiatköp, även nya köp efter startimport. Ingen automatisk bokföring.":"Reviewed import of external fiat purchases, including new purchases after initial import. No automatic booking."}</p>
      <button class="refresh" data-act="revxpreview" ${disabled}>${sv?"Förhandsgranska":"Preview"}</button>
      ${this._revxMessage?`<p class="note">${esc(this._revxMessage)}</p>`:""}
      ${p?`<p class="note">${esc(this._date(new Date(p.start_ms).toISOString()))} – ${esc(this._date(new Date(p.end_ms).toISOString()))} · ${esc(p.new_count)} ${sv?"nya händelser":"new events"}</p><div class="event-preview">${p.purchases.map(r=>`<div><b>${esc(this._date(r.at))} · ${esc(r.symbol)}</b><small>${esc(r.paid+" "+r.currency+" → "+r.received+" "+r.symbol)} · ${sv?"avgift":"fee"}: ${esc(r.fee+" "+r.symbol)}</small></div>`).join("")}</div>
      <label class="import-label"><span><input type="checkbox" data-revx="review" ${this._revxReviewed?"checked":""}> ${p.incremental?(sv?"Jag bekräftar att tidigare bokförda köp är korrekta och att nya köp har nettomängd efter avgift, debiterat fiatbelopp som total kostnad och inte redan bokförts.":"I confirm the existing booked purchases and the new net received quantities, total fiat cost and no duplicate booking."):(sv?"Jag bekräftar nollsaldo vid periodstart, att redovisad mottagen mängd är efter avgift, att debiterat fiatbelopp är total kostnad och att köpen inte redan bokförts i annan portföljhistorik.":"I confirm zero opening balance, received amounts net of fees, source fiat debits as total cost, and no overlapping booked history.")}</span></label>
      <button class="refresh" data-act="revxcommit" ${!this._revxReviewed||this._revxBusy?"disabled":""}>${sv?"Bokför granskad import":"Book reviewed import"}</button>`:""}`:""}</div>`;
    }
    _chips(list,selected,action){return list.map(x=>`<button class="chip ${x===selected?"active":""}" data-act="${action}" data-value="${esc(x)}" aria-pressed="${x===selected}">${esc(x)}</button>`).join("");}
    _metric(label,value,sign=null){return `<div class="metric"><span>${esc(label)}</span><b class="${numeric(sign)?(Number(sign)>0?"gain":Number(sign)<0?"loss":""):""}">${esc(value)}</b></div>`;}
    _quoteAt(q){return q?.timestamp_kind==="exchange_date"?q.observed_date:this._date(q?.at);}
    _quality(r){
      const f=r.fallback?.[this._currency], sv=this._lang==="sv";
      if(r.kind==="fund"&&f?.kind==="sensor")return sv?"HA-sensor · kursdatum saknas":"HA sensor · price date unavailable";
      return f?(sv?{last:"Senast känd",daily_last:"Dagsstängning",sensor:"HA-sensor",manual:"Manuell"}:{last:"Last known",daily_last:"Daily close",sensor:"HA sensor",manual:"Manual"})[f.kind]:this._t.unpriced;
    }
    _currentClosedDaily(r,now=Date.now()){
      const f=r.fallback?.[this._currency];
      if(r.kind!=="equity"||!/^equity:(XNAS|XNYS):/.test(r.instrument_id||"")||f?.kind!=="daily_last"||f.timestamp_kind!=="exchange_date"||f.timezone!=="America/New_York")return false;
      const minute=now/60000;
      if(minute<US_SESSIONS[0][1]||minute>=US_SESSIONS.at(-1)[1])return false;
      if(US_SESSIONS.some(([open,close])=>open<=minute&&minute<close))return false;
      const last=US_SESSIONS.filter(([,close])=>close<=minute).at(-1);
      return !!last&&new Date(last[1]*60000).toISOString().slice(0,10)===f.observed_date;
    }
    _coverage(rows,total){
      const sv=this._lang==="sv", c=this._currency;
      const issues=rows.filter(r=>!numeric(r.values[c]));
      if(!issues.length)return "";
      const count=kind=>issues.filter(r=>r.fallback?.[c]?.kind===kind).length;
      const closed=issues.filter(r=>this._currentClosedDaily(r)).length;
      const text=sv?["Ordinarie","HA","Dagsstängning","Inaktuella","Manuella","Saknas"]:["Primary","HA","Daily close","Stale","Manual","Missing"];
      const counts=[total.priced_count,count("sensor"),closed,count("last")+count("daily_last")-closed,count("manual"),issues.filter(r=>!r.fallback?.[c]).length];
      const warn=counts[3]||counts[4]||counts[5];
      return `<button class="chip ${warn?"warn":""}" data-act="coverage" aria-expanded="${!!this._showCoverage}">${esc(counts.map((n,i)=>n?text[i]+" "+n:"").filter(Boolean).join(" · "))} ${this._showCoverage?"⌃":"⌄"}</button>
        ${this._showCoverage?issues.map(r=>{
          const f=r.fallback?.[c];
          return `<div class="note"><b>${esc(r.symbol)} · ${esc(r.account)}</b> · ${esc(this._quality(r))}
          ${f?esc(" · "+f.source+" · "+this._quoteAt(f)+" · ≈ "+this._money(f.value)):esc(" · "+(r.quote_status==="observed"||r.kind==="cash"?this._t.missingFx:r.quote_status))}</div>`;
        }).join(""):""}`;
    }
    _pricePanel(r){
      if(r.kind==="cash"||!r.key)return "";
      const sv=this._lang==="sv", f=r.fallback?.[this._currency], rule=r.rule||{};
      const draft=this._priceDraft.get(r.key)||{sensor:rule.sensor||"",price:rule.manual?.price||"",currency:rule.manual?.currency||this._currency};
      const attr=k=>`data-price="${k}" data-key="${esc(r.key)}"`;
      return `<div class="section">
       ${f?`<p class="note">≈ ${esc(this._quality(r))} · ${esc(f.source)} · ${esc(this._quoteAt(f))} · ${esc(f.price)} ${esc(f.currency)}${f.fx?esc(" · FX "+f.fx.rate+" · "+this._date(f.fx.observed_at)):""}</p>`:""}
       <button class="chip" data-act="priceedit" data-value="${esc(r.key)}" aria-expanded="${this._priceEdit===r.key}">${sv?"Reservkurser":"Fallback prices"} ${this._priceEdit===r.key?"⌃":"⌄"}</button>
       ${this._priceEdit===r.key?`<div class="note">${r.kind==="fund"?(sv?"Ange en matchande HA-sensor eller manuell kurs. Sensoruppdateringen får vara högst 7 dygn gammal; fondkursens datum kan saknas. Töm fälten och spara för att ta bort egna val.":"Enter a matching HA sensor or manual price. Sensor updates may be up to 7 days old; the fund price date may be unavailable. Clear fields and save to remove settings."):(sv?"MarketInsights → HA-sensor (högst 2 h) → senast kända kurs (7 dygn) → manuell kurs (7 dygn). Ange pris per enhet. Töm fälten och spara för att ta bort egna val.":"MarketInsights → HA sensor (2 h) → last known (7 days) → manual (7 days). Enter a unit price. Clear fields and save to remove settings.")}</div>
       <div class="price-fields">
       <label>HA · ${esc(r.symbol)}<input ${attr("sensor")} value="${esc(draft.sensor)}" placeholder="sensor.…"></label>
       <label>${sv?"Manuell kurs":"Manual price"}<input inputmode="decimal" ${attr("price")} value="${esc(draft.price)}"></label>
       <label>${sv?"Valuta":"Currency"}<select ${attr("currency")}>${["SEK","USD"].map(c=>`<option ${c===draft.currency?"selected":""}>${c}</option>`).join("")}</select></label>
       <button class="refresh" data-act="pricesave" data-value="${esc(r.key)}" ${this._priceBusy?"disabled":""}>${sv?"Spara":"Save"}</button></div>
       <div class="note">${rule.sensor&&!r.sensor_valid?(sv?"Sensorn saknar giltig kurs. ":"No valid sensor quote. "):""}${rule.manual?esc((sv?"Manuell kurs sparad ":"Manual price saved ")+this._date(rule.manual.at)):""} ${r.manual_expired?(sv?"Utgången. Rensa och spara innan du anger samma kurs igen.":"Expired. Clear and save before re-entering the same price."):""} ${esc(this._priceMessage)}</div>`:""}</div>`;
    }
    _priceInput(el){
      const r=this._data?.holdings.find(x=>x.key===el.dataset.key);
      if(!r)return;
      const draft=this._priceDraft.get(r.key)||{sensor:r.rule?.sensor||"",price:r.rule?.manual?.price||"",currency:r.rule?.manual?.currency||this._currency};
      draft[el.dataset.price]=el.value;this._priceDraft.set(r.key,draft);
    }
    async _savePrice(key){
      const draft=this._priceDraft.get(key);
      if(!draft||this._priceBusy)return;
      this._priceBusy=true;this._priceMessage="";this._render();
      try{
        await this._hass.callApi("POST","my_portfolio",{action:"set_price_rule",data:{key,sensor:draft.sensor.trim(),price:draft.price.trim().replace(",","."),currency:draft.currency}});
        this._priceDraft.delete(key);this._priceEdit=null;this._priceMessage=this._lang==="sv"?"Sparat":"Saved";await this._load();
      }catch(e){this._priceMessage=this._lang==="sv"?"Kontrollera sensor, symbol, valuta, tidsstämpel och positiv kurs.":this._errorText(e);}
      finally{this._priceBusy=false;this._render();}
    }
    async _saveTradeFee(key){
      const amount=this._feeDrafts.get(key);
      if(this._feeBusy||typeof amount!=="string"||!amount.trim())return;
      this._feeBusy=true;this._feeMessage="";
      try{
        await this._hass.callApi("POST","my_portfolio",{action:"confirm_trade_fee",data:{key,amount:amount.trim().replace(",","."),reviewed:true}});
        this._feeDrafts.delete(key);this._feeMessage=this._lang==="sv"?"Avgiften är sparad.":"Fee saved.";await this._load();
      }catch(e){this._feeMessage=this._lang==="sv"?"Kunde inte spara avgiften. Kontrollera beloppet.":"Could not save fee. Check the amount.";}
      finally{this._feeBusy=false;this._render();}
    }
    _tradeFeePanel(r){
      const rows=(r.cost_basis?.timeline||[]).filter(e=>e.trade_fee),sv=this._lang==="sv";
      if(!rows.length)return "";
      return `<details class="section"><summary>${sv?"Avgifter för Revolut-köp":"Revolut purchase fees"}</summary><p class="note">${sv?"Ange avgiften som redan ingår i köpets totalbelopp. Den läggs inte till en gång till.":"Enter the fee already included in the purchase total. It is not charged again."}</p>${rows.map(e=>{const f=e.trade_fee,value=this._feeDrafts.get(f.key)??f.amount??"";return `<div class="price-fields"><label>${esc(this._date(e.at))} · ${sv?"Totalt":"Total"} ${esc(f.total)} ${esc(f.currency)}<input type="text" inputmode="decimal" data-fee="${esc(f.key)}" value="${esc(value)}" placeholder="0,00" ${this._feeBusy?"disabled":""}></label><button class="chip" data-act="feesave" data-value="${esc(f.key)}" ${this._feeBusy?"disabled":""}>${sv?"Spara avgift":"Save fee"}</button></div>`;}).join("")}${this._feeMessage?`<p class="note">${esc(this._feeMessage)}</p>`:""}</details>`;
    }
    _basisLegend(r,basis,hidden,currency=this._currency){
      if(!numeric(basis?.average))return "";
      const sv=this._lang==="sv", key=r.key||r.symbol;
      const price=new Intl.NumberFormat(this._locale,{style:"currency",currency,maximumFractionDigits:r.kind==="crypto"?8:4});
      const toggle=(id,title,v)=>`<button class="chip ref-toggle" data-act="basis" data-key="${esc(key)}" data-value="${id}" aria-pressed="${!hidden.has(id)}"><span class="basis-key ${id}"></span>${esc(title)} ${esc((basis.market_fx?"≈ ":"")+price.format(Number(v)))}</button>`;
      const split=numeric(basis.average_ex_fees);
      const funding=currency==="SEK"&&(r.cost_basis?.timeline||[]).some(e=>e.fx_reference?.source==="revolut_cash_funding");
      return `<div class="ref-legend">${toggle("incl",sv?"Inkl. avgifter":"Incl. fees",basis.average)}
        ${split?toggle("excl",sv?"Exkl. avgifter":"Excl. fees",basis.average_ex_fees):""}</div>
        <div class="note">${split?(sv?"Grön över inköpskostnaden · orange när kursen täcker köpet men inte hela avgiften · röd under inköpskursen":"Green above total cost · amber before fees are covered · red below purchase price"):(sv?"Avgiften kan inte särskiljas. Färgen följer totalkostnaden.":"Fee breakdown unavailable. Colors follow total cost.")}${basis.market_fx?" · "+esc(funding?(sv?"Omräkning utifrån matchade insättningar när tillgängligt":"Converted using matched deposits when available"):this._t.fxReference):""}</div>`;
    }
    _accountGroup(r){
      if(r.origin==="pp"&&r.broker==="revolut")return "revolut";
      return {revstock:"revolut",revx:"revx",nordnet:"nordnet",pp:"legacy"}[r.origin]||"unknown";
    }
    _brokerSummary(rows,data){
      const sv=this._lang==="sv", c=this._currency;
      const groups=[{id:"revolut",name:"Revolut",origins:["revolut","revx"],kinds:["equity","crypto"]},
                    {id:"nordnet",name:"Nordnet",origins:["nordnet"],kinds:["equity","fund"]},
                    {id:"other",name:sv?"Övriga konton":"Other accounts",origins:["legacy","unknown"],kinds:["equity","fund","crypto"]}];
      const names=sv?{equity:"Aktier",fund:"Fonder",crypto:"Krypto"}:{equity:"Equities",fund:"Funds",crypto:"Crypto"};
      const quote=r=>numeric(r.values?.[c])?{v:Number(r.values[c]),approx:false}:numeric(r.fallback?.[c]?.value)?{v:Number(r.fallback[c].value),approx:true}:null;
      const format=(n,approx)=>n===null?"—":(approx?"≈ ":"")+this._money(n);
      const valueRow=(title,list,unavailable=false)=>{
        if(unavailable)return `<div class="broker-line"><span>${esc(title)}</span><b>—</b><small>—</small></div>`;
        const values=list.map(quote),known=values.every(Boolean);
        const value=known?values.reduce((n,x)=>n+x.v,0):null;
        const bases=list.map(r=>r.cost_basis?.currencies?.[c]);
        const costKnown=known&&bases.every(x=>numeric(x?.invested));
        const cost=costKnown?bases.reduce((n,x)=>n+Number(x.invested),0):null;
        const pnl=costKnown&&list.length?value-cost:null;
        const approx=values.some(x=>x?.approx)||bases.some(x=>x?.market_fx);
        return `<div class="broker-line"><span>${esc(title)}</span><b>${esc(format(value,values.some(x=>x?.approx)))}</b>${pnl===null?"<small>—</small>":`<small class="${pnl>0?"gain":pnl<0?"loss":""}">${esc((pnl>0?"+ ":"")+format(pnl,approx))}</small>`}</div>`;
      };
      return `<div class="broker-grid">${groups.map(g=>{
        const members=rows.filter(r=>g.origins.includes(this._accountGroup(r)));
        if(!members.length)return "";
        const investments=members.filter(r=>r.kind!=="cash");
        const categories=[...g.kinds,...new Set(investments.map(r=>r.kind).filter(k=>!g.kinds.includes(k)))];
        const cashAccounts=new Map();
        for(const r of members){const key=this._accountGroup(r)+":"+(r.account||"");if(!cashAccounts.has(key))cashAccounts.set(key,{first:r,rows:[]});if(r.kind==="cash")cashAccounts.get(key).rows.push(r);}
        const cashLines=[...cashAccounts.values()].map(({first,rows:accountRows})=>{
          const label=first.account||({revx:"Revolut X",revolut:"Revolut",nordnet:"Nordnet"}[this._accountGroup(first)]||g.name);
          const values=accountRows.map(r=>{const p=numeric(r.prices?.[c])?Number(r.prices[c]):numeric(r.fallback?.[c]?.unit_price)?Number(r.fallback[c].unit_price):null;return numeric(r.available)&&p!==null?{v:Number(r.available)*p,approx:!numeric(r.prices?.[c])}:null;});
          const stale=this._accountGroup(first)==="revx"&&(!data.balances_available||data.balances_stale);
          const total=!stale&&values.every(Boolean)?values.reduce((n,x)=>n+x.v,0):null;
          return `<div class="broker-line cash-line"><span>${esc((sv?"Kontanter · ":"Cash · ")+label)}</span><b>${esc(format(total,values.some(x=>x?.approx)))}</b></div>`;
        });
        const lines=categories.map(kind=>{
          const items=investments.filter(r=>r.kind===kind);
          const stale=kind==="crypto"&&g.id==="revolut"&&(!data.balances_available||data.balances_stale);
          const accounts=new Map();
          for(const r of items){const key=this._accountGroup(r)+":"+(r.account||"");if(!accounts.has(key))accounts.set(key,[]);accounts.get(key).push(r);}
          const breakdown=accounts.size>1?[...accounts.values()].map(a=>valueRow("↳ "+(a[0].account||g.name),a,stale)).join(""):"";
          return valueRow(names[kind]||kind,items,stale)+breakdown;
        });
        const parts=members.map(r=>{
          if(r.kind!=="cash")return quote(r);
          const price=numeric(r.prices?.[c])?Number(r.prices[c]):numeric(r.fallback?.[c]?.unit_price)?Number(r.fallback[c].unit_price):null;
          return numeric(r.available)&&price!==null?{v:Number(r.available)*price,approx:!numeric(r.prices?.[c])}:null;
        });
        const stale=members.some(r=>this._accountGroup(r)==="revx")&&(!data.balances_available||data.balances_stale);
        const sum=!stale&&parts.every(Boolean)?parts.reduce((n,x)=>n+x.v,0):null;
        const total=`<div class="broker-line broker-total"><span>${sv?"Summa inkl. tillgängliga kontanter":"Total incl. available cash"}</span><b>${esc(format(sum,parts.some(x=>x?.approx)))}</b></div>`;
        return `<div class="broker-card"><div class="broker-head"><b>${esc(g.name)}</b><small>${sv?"Värde · orealiserat":"Value · unrealized"}</small></div>${lines.join("")}${cashLines.join("")}${total}</div>`;
      }).join("")}</div>`;
    }
    _accountBadge(r){
      const group=this._accountGroup(r),sv=this._lang==="sv";
      const fallback={revolut:"Revolut",revx:"Revolut X",nordnet:"Nordnet",legacy:sv?"Tidigare import":"Legacy import",unknown:sv?"Okänt konto":"Unknown account"};
      const label=r.account||fallback[group];
      const icon=group==="nordnet"?"/my_portfolio/nordnet.webp":["revolut","revx"].includes(group)?"/my_portfolio/revolut.svg":null;
      return `<small class="account-badge">${icon?`<img src="${icon}" alt="" loading="lazy">`:""}<span>${esc(label)}</span>${r.origin==="pp"?`<span> · ${sv?"kontots ursprung PP":"account originated in PP"}</span>`:""}</small>`;
    }
    _dailyTimeline(timeline,timezone){
      if(typeof timezone!=="string"||!timezone)return null;
      try{
        const fmt=new Intl.DateTimeFormat("en-US",{timeZone:timezone,year:"numeric",month:"2-digit",day:"2-digit"});
        return (timeline||[]).filter(e=>Number.isFinite(Date.parse(e.at))).sort((a,b)=>Date.parse(a.at)-Date.parse(b.at)).map(e=>{
          const parts=Object.fromEntries(fmt.formatToParts(new Date(e.at)).map(p=>[p.type,p.value]));
          return {...e,at:`${parts.year}-${parts.month}-${parts.day}T00:00:00Z`};
        });
      }catch(e){return null;}
    }
    _row(r,index){
      const t=this._t,c=this._currency,open=this._expanded===(r.key||r.symbol);
      const fallback=r.fallback?.[c], prefix=fallback?"≈ ":"";
      const reason=fallback?this._quality(r):{missing:t.unpriced,unmapped:t.unmapped,ambiguous:t.ambiguous,stale:t.staleQuote}[r.quote_status]||(!numeric(r.prices[c])?t.missingFx:"");
      const a=r.analysis||{}, signal=["BUY","HOLD","SELL"].includes(a.signal)?a.signal:"";
      const pct=numeric(r.allocation[c])?this._amount(r.allocation[c],1)+"%":"—";
      const plot=this._assetCharts.get(r.instrument_id+":"+c+":"+this._assetPeriod);
      const original=r.cost_basis?.currencies?.[c];
      const basis=fallback&&original?{...original,unrealized:fallback.unrealized,unrealized_pct:Number(original.invested)>0&&numeric(fallback.unrealized)?100*Number(fallback.unrealized)/Number(original.invested):null}:original;
      const basisText=basis?.market_fx?"≈ ":"";
      const historicalRefs=(r.cost_basis?.timeline||[]).filter(e=>e.fx_reference?.observed_at||e.fx_reference?.trade_date||e.fx_reference?.source==="revolut_cash_funding");
      const histRef=historicalRefs.at(-1)?.fx_reference;
      const hidden=this._hiddenBasis.get(r.key||r.symbol)||new Set();
      const daily=!!plot?.daily, chartCurrency=daily?plot.currency:c;
      const chartBasis=r.cost_basis?.currencies?.[chartCurrency];
      const dailySteps=daily?this._dailyTimeline(r.cost_basis?.timeline,plot?.timezone):null;
      const dailyHasBasis=!!dailySteps?.some(e=>numeric(e.average?.[chartCurrency]));
      const chart=plot?.loading?"":daily
        ?graph(plot?.points,this._locale,chartCurrency,4*86400000,dailyHasBasis?dailySteps:null,t,"daily","",hidden,true)
        :graph(plot?.points,this._locale,c,this._assetPeriod==="1Y"?3*3600000:90*60000,r.cost_basis?.timeline||[],t,r.kind,r.instrument_id,hidden);
      return `<div class="holding"><button class="holding-row" data-act="holding" data-value="${esc(r.key||r.symbol)}" aria-expanded="${open}">
        <span class="coin" style="--coin:${PALETTE[index%PALETTE.length]}">${esc(SYM[r.symbol]||r.symbol.slice(0,3))}</span>
        <span class="identity"><b>${esc(r.name)}</b><small>${esc(r.symbol)} · ${esc(this._amount(r.quantity,12))}</small>${this._accountBadge(r)}</span>
        ${signal?`<span class="signal ${signal.toLowerCase()}">${signal}</span>`:""}
        <span class="wideprice"><small>${esc(t.price)}</small><b>${esc(prefix+this._money(fallback?.unit_price??r.prices[c],r.kind))}</b></span><span class="widescore"><small>${esc(t.score)} / ${esc(t.risk)}</small><b>${esc(numeric(a.market_score)?this._amount(a.market_score,1):"—")} / ${esc(numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}</b></span><span class="rowvalue"><b>${esc(prefix+this._money(fallback?.value??r.values[c]))}</b><small>${esc(reason||pct)}</small>${numeric(basis?.unrealized)?`<small class="${Number(basis.unrealized)>0?"gain":Number(basis.unrealized)<0?"loss":""}">${esc((basisText||prefix)+this._money(basis.unrealized))} · ${esc(this._amount(basis.unrealized_pct,2))}%</small>`:""}</span><span class="chev">${open?"⌃":"⌄"}</span>
      </button>${open?`<div class="holding-detail"><div class="metrics compact">
        ${this._metric(t.price,prefix+this._money(fallback?.unit_price??r.prices[c],r.kind))}${this._metric(t.share,pct)}
        ${this._metric(t.quantity,this._amount(r.quantity,18)+" "+r.symbol)}${this._metric(t.quote,(fallback?.source||r.quote_source||t.unavailable)+(fallback?" · "+this._quoteAt(fallback):r.quote_at?" · "+this._date(r.quote_at):"")+(r.quote_session==="closed"?" · "+t.closed:""))}
        ${this._metric(t.score,numeric(a.market_score)?this._amount(a.market_score,1):"—")}${this._metric(t.risk,numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}
        ${basis&&numeric(basis.average)?this._metric(t.basis,basisText+this._money(basis.average,r.kind))+this._metric(t.invested,basisText+this._money(basis.invested))+this._metric(t.pnl,numeric(basis.unrealized)?(basisText||prefix)+this._money(basis.unrealized):"—"):""}
        ${basis?.market_fx&&histRef?this._metric(histRef.source==="revolut_cash_funding"?(this._lang==="sv"?"Genomsnittlig valutakurs från matchade insättningar":"Average exchange rate from matched deposits"):t.fxReference,"USD/SEK "+this._amount(histRef.rate,6)+(histRef.source==="revolut_cash_funding"?"":" · "+(histRef.trade_date||this._date(histRef.observed_at)))+(histRef.source==="nordnet_csv"?(this._lang==="sv"?" · Nordnet, avrundad":" · Nordnet, rounded"):"")):""}
        ${r.fx?.[c]?this._metric(t.fx,r.fx[c].base+"/"+r.fx[c].target+" "+this._amount(r.fx[c].rate,6)+" · "+this._date(r.fx[c].observed_at)+(r.fx[c].session==="closed"?" · "+t.closed:"")):""}
        </div>${this._tradeFeePanel(r)}${this._pricePanel(r)}${r.instrument_id?`<div class="section-top"><b>${esc(t.marketHistory)}</b><div class="chips">${this._chips(Object.keys(ASSET_PERIODS),this._assetPeriod,"assetperiod")}</div></div>${!daily&&r.quote_source==="easy_stock"?`<p class="note">${this._lang==="sv"?"Aktuell kurs: Easy Stock. Grafen använder sparad historik från MarketInsights och kan ha en annan källa.":"Current quote: Easy Stock. The chart uses saved MarketInsights history, which may have a different source."}</p>`:""}${daily?`<p class="note">${esc(this._lang==="sv"?`Easy Stock · dagliga stängningskurser i ${chartCurrency} · justeringar okända. ${dailyHasBasis?"Inköp visas per börsdag; kurspunkterna saknar klockslag.":"Inköpslinjer saknas; färgen visar periodens förändring."}`:`Easy Stock · daily closing prices in ${chartCurrency} · adjustments unknown. ${dailyHasBasis?"Trades are shown by exchange date; closing points have no time.":"Cost lines unavailable; color shows the period change."}`)}</p>${dailyHasBasis?this._basisLegend(r,chartBasis,hidden,chartCurrency):""}`:this._periodChange(plot?.points,this._assetPeriod,true,r.kind)+this._basisLegend(r,basis,hidden)}${chart||`<div class="empty">${esc(plot?.loading?t.loading:daily?(this._lang==="sv"?"För få dagskurser i vald period":"Too few daily prices in the selected period"):t.marketUnavailable)}</div>`}`:""}</div>`:""}</div>`;
    }
    _cashRow(r){
      const c=this._currency,sv=this._lang==="sv";
      const account=r.account||(r.origin==="revx"?"Revolut X":(sv?"Konto":"Account"));
      const value=r.values?.[c], price=r.prices?.[c];
      return `<div class="holding-row cash-row"><span class="coin">${esc(SYM[r.symbol]||r.symbol.slice(0,3))}</span>
        <span class="identity"><b>${esc(r.symbol)}</b>${this._accountBadge({...r,account})}<small>${esc(this._amount(r.quantity,12))} ${esc(r.symbol)}</small>${r.symbol!==c&&numeric(price)?`<small>${sv?"Växelkurs":"Exchange rate"}: ${esc(this._money(price))} / ${esc(r.symbol)}</small>`:""}</span>
        <span class="rowvalue"><b>${esc(this._money(value))}</b>${!numeric(value)?`<small>${esc(this._t.missingFx)}</small>`:""}</span></div>`;
    }
    _allocation(rows,total){
      const t=this._t,c=this._currency;
      if(!total.complete||!numeric(total.value)||Number(total.value)<=0)return `<div class="empty">${esc(t.unavailable)}</div>`;
      return `<div class="allocation-bar">${rows.map((r,i)=>numeric(r.allocation[c])?`<span title="${esc(r.name)}" style="width:${Math.max(0,Math.min(100,Number(r.allocation[c])))}%;background:${PALETTE[i%PALETTE.length]}"></span>`:"").join("")}</div>
      <div class="allocation-list">${rows.map((r,i)=>`<div><i style="background:${PALETTE[i%PALETTE.length]}"></i><span>${esc(r.symbol)}</span><b>${esc(this._amount(r.allocation[c],1))}%</b></div>`).join("")}</div>`;
    }
    _render(){
      const t=this._t,c=this._currency,d=this._data;
      const css=`<style>
      :host{display:block;container-type:inline-size;color:#e9f1fb;font-family:var(--primary-font-family,system-ui,sans-serif);--muted:#9aabbb;--green:#48dfa0}
      *{box-sizing:border-box}ha-card{overflow:hidden;background:linear-gradient(145deg,#172535,#101a27 62%);color:#e9f1fb;border:1px solid #293d50;border-radius:20px;padding:17px}
      button{font:inherit;color:inherit;cursor:pointer;background:transparent;border:0}button:focus-visible{outline:2px solid #48dfa0;outline-offset:2px}button:disabled{opacity:.42;cursor:not-allowed}
      .header,.section-top,.holding-row,.footer{display:flex;align-items:center;gap:8px}.header{margin-bottom:16px}.header img{width:39px;height:39px;border-radius:10px}.header .title{flex:1;min-width:0}.title strong{font-size:17px;display:block}.title small,.scope,small,.muted{color:var(--muted);font-size:11px}
      .identity .account-badge{display:flex;align-items:center;gap:4px}.account-badge img{width:14px;height:14px;border-radius:4px;object-fit:contain;flex:none}.account-filters{justify-content:flex-start;margin:8px 0}.account-filter-note{margin-top:5px}
      .chips{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end}.chip{padding:5px 8px;border-radius:8px;background:#233446;color:#aabed0;font-size:12px;white-space:nowrap}.chip.active{background:#285b4c;color:#b8ffe0;font-weight:700}
      .value-label{color:var(--muted);font-size:12px}.hero{font-size:clamp(23px,6vw,36px);font-weight:750;line-height:1.13;letter-spacing:-.7px;margin:4px 0 5px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.subline{font-size:12px;color:#aabed0}.badge{display:inline-flex;font-size:11px;color:#b7f9d6;background:#214a3b;padding:4px 8px;border-radius:8px;white-space:nowrap}.badge.warn{color:#ffd694;background:#5a4328}
      .metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:13px 0}.metric{background:#1b2b3c;border:1px solid #2b3d50;border-radius:10px;padding:8px 10px;min-width:0}.metric span{display:block;color:#a0b0be;font-size:11px}.metric b{display:block;font-size:14px;overflow-wrap:anywhere;margin-top:3px;font-variant-numeric:tabular-nums}.compact{margin:8px 0}
      .broker-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:7px;margin:9px 0}.broker-card{background:#152a3a;border:1px solid #2b3d50;border-radius:10px;padding:8px 10px}.broker-head{display:flex;align-items:baseline;justify-content:space-between;gap:8px;margin-bottom:3px}.broker-head b{font-size:13px}.broker-line{display:flex;align-items:baseline;gap:7px;padding:2px 0;font-size:12px;line-height:1.25}.broker-line span{flex:1;min-width:0;overflow-wrap:anywhere;color:var(--muted)}.broker-line b,.broker-line small{font-variant-numeric:tabular-nums;white-space:nowrap}.broker-line small{font-size:11px}.cash-line,.broker-total{border-top:1px solid #293d50;margin-top:3px;padding-top:4px}.cash-line+.cash-line{border-top:0;margin-top:0;padding-top:2px}
      .section{border-top:1px solid #293d50;padding-top:12px;margin-top:13px}.section-top{justify-content:space-between;margin:0 0 9px;flex-wrap:wrap}.section-top b{font-size:14px}.section-toggle{display:flex;justify-content:space-between;align-items:center;width:100%;padding:0;text-align:left;font-weight:700;font-size:14px}
      .chart{margin:5px 0 8px}.chart-plot{display:flex;align-items:stretch;gap:6px}.chart-axis{flex:0 0 82px;position:relative;font-size:10px;color:var(--muted);font-variant-numeric:tabular-nums;text-align:right}.chart-axis span{position:absolute;right:0;white-space:nowrap;transform:translateY(-50%)}.chart-axis span:nth-child(1){top:26.2%}.chart-axis span:nth-child(2){top:54.5%}.chart-axis span:nth-child(3){top:82.8%}.chart svg{width:calc(100% - 88px);min-width:0;height:130px;overflow:visible}.chart-labels{padding-left:88px;display:flex;justify-content:space-between;gap:6px;color:var(--muted);font-size:10px}.empty{padding:18px 8px;text-align:center;border-radius:10px;background:#142332;color:var(--muted);font-size:12px}
      .holding{border-bottom:1px solid #293d50}.holding:last-child{border-bottom:0}.holding-row{width:100%;padding:9px 0;text-align:left}.coin{width:34px;height:34px;flex:none;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--coin) 22%,#142333);color:var(--coin);font-weight:800;font-size:15px}.identity{flex:1;min-width:0}.identity b,.rowvalue b{display:block;font-size:13px;overflow-wrap:anywhere}.identity small,.rowvalue small{display:block;line-height:1.35}.rowvalue{text-align:right;max-width:48%;font-variant-numeric:tabular-nums}.chev{color:var(--muted);font-size:15px}.holding-detail{background:#132231;border-radius:10px;padding:8px 10px;margin-bottom:8px}.signal{font-size:10px;font-weight:800;border-radius:5px;padding:4px 6px}.buy{background:#1f7450;color:white}.sell{background:#a63d4d;color:white}.hold{background:#516173;color:white}
      .allocation-bar{height:13px;display:flex;overflow:hidden;border-radius:7px;background:#233446;margin:12px 0}.allocation-bar span{height:100%}.allocation-list{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.allocation-list div{display:flex;align-items:center;gap:6px;min-width:0;font-size:12px}.allocation-list i{height:8px;width:8px;border-radius:50%;flex:none}.allocation-list b{margin-left:auto}.footer{justify-content:space-between;font-size:11px;color:var(--muted);flex-wrap:wrap;margin-top:10px}.refresh{border-radius:8px;background:#26473f;padding:7px 10px;color:#bbf6d8;font-size:12px}.note{font-size:11px;color:var(--muted);line-height:1.4;margin:5px 0 0}.error{color:#ffb19a}.retry{background:#294359;padding:8px 12px;border-radius:8px;margin-top:8px}.small{width:100%;text-align:left;padding:9px 0;color:#aabed0;font-size:12px}.warning{color:#ffd694}
      .import-header{display:flex;align-items:center;gap:12px;min-width:0}.import-header .import-toggle{display:flex;align-items:center;gap:6px;flex:0 0 auto;font-weight:700;font-size:14px}.import-tabs{display:flex;gap:6px;overflow-x:auto;white-space:nowrap;flex-wrap:nowrap;min-width:0;flex:1;padding:2px 0}.import-tabs .chip{flex:0 0 auto}.import-content{padding-top:6px}.filepick{display:inline-flex;position:relative;cursor:pointer;overflow:hidden}.filepick:focus-within{outline:2px solid #9af4c8}.filepick input{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%}.filerow{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 0;font-size:12px;overflow-wrap:anywhere}.txchips{margin:8px 0;flex-wrap:wrap}.txlist{max-height:420px}.ref-legend{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.ref-toggle[aria-pressed="false"]{opacity:.6;text-decoration:line-through}.ref-toggle .excl{border-top:2px dotted #60baff}.basis-key{display:inline-block;width:25px;border-top:2px dashed #f5f8ff;margin-right:6px;vertical-align:middle}.import-label input[type=text]{min-width:0;background:#213449;color:#e9f1fb;padding:8px;border:1px solid #3a526a;border-radius:8px}.gain{color:#48dfa0!important}.loss{color:#f06674!important}.period-change{display:flex;flex-direction:column;gap:3px;margin:6px 0}.period-change small{color:var(--muted);font-size:11px}.wideprice,.widescore{display:none}.import-panel{padding-top:10px}.import-label{display:grid;gap:4px;margin:9px 0;font-size:12px}.import-label input[type=file],.import-label select{max-width:100%;background:#213449;color:#e9f1fb;padding:8px;border:1px solid #3a526a;border-radius:8px}.event-preview{max-height:260px;overflow:auto}.event-preview div{border-bottom:1px solid #293d50;padding:7px}.event-preview b,.event-preview small{display:block}
      @container (min-width:700px){ha-card{padding:22px;max-width:1400px;margin:auto}.metrics:not(.compact){grid-template-columns:repeat(4,minmax(0,1fr))}.chart svg{height:220px}.holding-row{gap:16px}.wideprice,.widescore{display:block;text-align:right;flex:0 0 135px}.wideprice b,.widescore b{display:block;font-size:14px}.rowvalue{min-width:145px}.allocation-list{grid-template-columns:repeat(4,minmax(0,1fr))}.holding-detail .metrics{grid-template-columns:repeat(3,minmax(0,1fr))}.import-panel{max-width:850px}.chart-labels{font-size:12px}}
      @media(max-width:400px){ha-card{padding:12px}.chip{padding:4px 6px;font-size:11px}.header img{width:34px;height:34px}.chart svg{height:112px}.rowvalue b{font-size:12px}.signal{font-size:9px;padding:3px 4px}.holding-row{gap:5px}}
      .price-fields{display:flex;flex-wrap:wrap;gap:8px;align-items:end;margin:8px 0}.price-fields label{display:grid;gap:4px;font-size:12px;min-width:0}.price-fields input,.price-fields select{box-sizing:border-box;max-width:100%;padding:8px;border:1px solid #879eb955;border-radius:8px;color:inherit;background:var(--card-background-color,#142839)}.chip.warn{color:#efb966;white-space:normal;margin-top:6px}
      </style>`;
      const header=`<div class="header"><img src="/my_portfolio/brand.png" alt=""><div class="title"><strong>My Portfolio</strong><small>${esc(d?.scope==="combined"?(this._lang==="sv"?"Aktier och fonder · Revolut X":"Equities and funds · Revolut X"):t.scope)}</small></div><div class="chips">${this._chips(["SEK","USD"],c,"currency")}</div></div>`;
      if(!d){this.shadowRoot.innerHTML=css+`<ha-card>${header}<div class="empty ${this._error?"error":""}">${esc(this._error||t.loading)}${this._error?`<br><button class="retry" data-act="retry">${esc(t.retry)}</button>`:""}</div></ha-card>`;return;}
      const total=d.totals[c],s=d.status||{}, rows=[...d.holdings].sort((a,b)=>(numeric(b.values[c])?Number(b.values[c]):-Infinity)-(numeric(a.values[c])?Number(a.values[c]):-Infinity));
      const investments=rows.filter(r=>r.kind!=="cash"), cashRows=rows.filter(r=>r.kind==="cash");
      const accountGroups=["revolut","revx","nordnet","legacy","unknown"].filter(k=>investments.some(r=>this._accountGroup(r)===k)||this._accountFilter===k);
      const visible=investments.filter(r=>(this._filter==="all"||r.kind===this._filter)&&(this._accountFilter==="all"||this._accountGroup(r)===this._accountFilter));
      const small=visible.filter(r=>numeric(r.allocation[c])&&Number(r.allocation[c])<2),main=visible.filter(r=>!small.includes(r));
      const history=this._history;
      const series=history&&(!history.scope||history.scope===d.scope)&&(!history.currency||history.currency===c)&&(!history.period||history.period===this._period)&&((history.group||"all")===this._historyGroup)?{verified:history.points||[],...history.series}:{verified:[]};
      const sv=this._lang==="sv";
      const labels=sv?{verified:"Kompletta",estimated:"Uppskattade",partial:"Delvärden"}:{verified:"Complete",estimated:"Estimated",partial:"Partial"};
      const options=Object.keys(labels).filter(k=>series[k]?.length);
      const latest=options.slice().sort((a,b)=>Date.parse(series[b].at(-1).t)-Date.parse(series[a].at(-1).t))[0];
      const quality=options.includes(this._historyQuality)?this._historyQuality:latest||"verified";
      const historyPoints=series[quality]||[], verified=quality==="verified"&&quality===latest;
      const chart=graph(historyPoints,this._locale,c,quality==="verified"?45*60000:22*60000,null,{},"equity","",new Set(),false,true);
      const qualityBar=options.some(k=>k!=="verified")?`<div class="chips">${options.map(k=>`<button class="chip ${k===quality?"active":""}" data-act="quality" data-value="${k}">${labels[k]}</button>`).join("")}</div><div class="note">${esc(labels[quality])} · ${esc(this._date(historyPoints.at(-1)?.t))} · ${esc(this._money(historyPoints.at(-1)?.v))}${quality==="partial"?(sv?" · Innehav utan pris ingår inte.":" · Unpriced holdings excluded."):""}</div>`:"";
      const status=!s.revx_enabled?t.inactive:d.balances_stale?t.stale:t.fresh;
      const estimated=numeric(total.estimated_value),approx=!!total.fallback_count;
      const value=total.complete?total.value:total.estimated_value??total.indicative_subtotal??total.priced_subtotal;
      const perf={...d.performance_summary?.[c]};
      if(estimated)Object.assign(perf,{total_result:perf.estimated_result,total_result_pct:perf.estimated_pct,unrealized_holdings:perf.estimated_unrealized,total_market_fx:true,unrealized_market_fx:true});
      const pmoney=(v,approx)=>numeric(v)?(approx?"≈ ":"")+this._money(v):"—";
      const returnText=pmoney(perf.holdings_unrealized,perf.holdings_unrealized_estimated)+(numeric(perf.holdings_unrealized_pct)?" ("+(Number(perf.holdings_unrealized_pct)>0?"+":"")+this._amount(perf.holdings_unrealized_pct,2)+" %)":"");
      const coverage=perf.security_count!==undefined?` · ${perf.basis_count}/${perf.security_count} ${this._lang==="sv"?"anskaffningsvärden":"cost bases"} · ${perf.net_flow_count}/${perf.flow_count} ${this._lang==="sv"?"kapitalflöden":"cash flows"}`:"";
      this.shadowRoot.innerHTML=css+`<ha-card>${header}
        <div class="section-top"><span class="value-label">${esc(total.complete?t.total:estimated?(sv?"Uppskattat portföljvärde":"Estimated portfolio value"):approx?(sv?"Uppskattat delbelopp":"Estimated subtotal"):t.partial)}</span><span class="badge ${d.balances_stale?"warn":""}">${esc(status)}</span></div>
        <div class="hero">${approx?"≈ ":""}${esc(this._money(value))}</div><div class="subline">${esc(t.current)}${!total.complete?` · ${total.priced_count}/${total.holding_count}`:""}</div>
        ${this._coverage(rows,total)}
        <div class="metrics">${this._metric(sv?"Anskaffningsvärde":"Cost basis",pmoney(perf.holdings_cost,perf.holdings_cost_estimated))}${this._metric(sv?"Innehavens värde":"Holdings value",pmoney(total.holdings_value,total.holdings_estimated))}${this._metric(t.cash,this._money(total.cash))}${this._metric(sv?"Orealiserad avkastning":"Unrealized return",returnText,perf.holdings_unrealized)}</div><div class="note">${esc((perf.scope_complete? (sv?"Baserat på importerad aktiedepå och avstämd krypto":"Based on imported equity account and reconciled crypto"):t.pending)+coverage+(perf.market_fx?" · "+t.fxReference:""))}</div>
        ${this._brokerSummary(rows,d)}
        <details class="note"><summary>${sv?"Fler nyckeltal":"More figures"}</summary><div class="metrics compact">${this._metric(t.cap,pmoney(perf.net_invested,perf.net_market_fx))}${this._metric(sv?"Totalresultat inkl. kontanter":"Total result incl. cash",pmoney(perf.total_result,perf.total_market_fx)+(numeric(perf.total_result_pct)?" ("+(Number(perf.total_result_pct)>0?"+":"")+this._amount(perf.total_result_pct,2)+" %)":""),perf.total_result)}</div><span>${sv?"Totalresultat i procent beräknas mot nettoinsatt; inte tidsviktad avkastning.":"Total result percentage is relative to net invested, not time-weighted return."}</span></details>
        <div class="footer"><span>${esc(t.last)}: ${esc(this._date(d.balance_as_of))}</span><button class="refresh" data-act="manual" ${(!s.manual_balance_available||this._manualPending)?"disabled":""}>${esc(t.refresh)}</button></div>
        <div class="note">${esc(t.next)}: ${esc(s.manual_balance_available?t.ready:this._date(s.next_manual_balance_poll))}</div>${this._manualError?`<div class="note error">${esc(t.manualFail)}</div>`:""}
        <div class="section"><button class="section-toggle" data-act="portfoliohistory" aria-expanded="${this._showPortfolioHistory}">${sv?"Innehavens utveckling":"Holdings history"}<span>${this._showPortfolioHistory?"⌃":"⌄"}</span></button>${this._showPortfolioHistory?`<div class="section-top"><span></span><div class="chips">${this._chips(PERIODS,this._period,"period")}</div></div>
        <div class="ref-legend"><span class="chip"><span style="color:#48dfa0">━━</span> ${sv?"Innehavens värde":"Holdings value"}</span><span class="chip"><span style="color:#60baff">╌╌</span> ${historyPoints.some(x=>x.basis_estimated)?"≈ ":""}${sv?"Anskaffningsvärde":"Cost basis"}</span></div>${qualityBar}${chart||`<div class="empty">${sv?"Historiken samlas från den här uppdateringen.":"History is recorded from this update."}</div>`}<p class="note">${sv?"Värde och anskaffningsvärde sparas från uppdateringen. Köp och försäljningar påverkar grafen; den visar inte ren avkastning.":"Value and cost basis are recorded from this update. Purchases and sales affect the chart; it is not pure investment return."}</p>`:""}</div>
        <div class="section"><div class="section-top"><b>${esc(t.holdings)} · ${visible.length}</b><div class="chips">${["all","equity","fund","crypto"].map(k=>`<button class="chip ${this._filter===k?"active":""}" data-act="filter" data-value="${k}">${esc((this._lang==="sv"?{all:"Alla",equity:"Aktier",fund:"Fonder",crypto:"Krypto",cash:"Kontanter"}:{all:"All",equity:"Equity",fund:"Funds",crypto:"Crypto",cash:"Cash"})[k])}</button>`).join("")}</div></div>
        <div class="chips account-filters">${["all",...accountGroups].map(k=>`<button class="chip ${this._accountFilter===k?"active":""}" data-act="accountfilter" data-value="${k}" aria-pressed="${this._accountFilter===k}">${esc((sv?{all:"Alla depåer",revolut:"Revolut",revx:"Revolut X",nordnet:"Nordnet",legacy:"Tidigare import",unknown:"Okänt konto"}:{all:"All accounts",revolut:"Revolut",revx:"Revolut X",nordnet:"Nordnet",legacy:"Legacy import",unknown:"Unknown account"})[k])}</button>`).join("")}</div>${this._accountFilter!=="all"?`<p class="note account-filter-note">${sv?"Listan är filtrerad. Sammanfattningen visar hela portföljen.":"List filtered. The summary shows the full portfolio."}</p>`:""}
        ${visible.length?main.map(r=>this._row(r,rows.indexOf(r))).join(""):`<div class="empty">${esc(d.balances_available?t.noHoldings:t.noBalance)}</div>`}
        ${small.length?`<button class="small" data-act="small" aria-expanded="${this._showSmall}">${this._showSmall?"⌃":"⌄"} ${esc(t.small)} (${small.length})</button>${this._showSmall?small.map(r=>this._row(r,rows.indexOf(r))).join(""):""}`:""}</div>
        ${cashRows.length?`<div class="section"><button class="section-toggle" data-act="cashsection" aria-expanded="${this._showCash}">${esc(t.cashType)} · ${cashRows.length}<span>${this._showCash?"⌃":"⌄"}</span></button>${this._showCash?cashRows.map(r=>this._cashRow(r)).join(""):""}</div>`:""}
        <div class="section"><button class="section-toggle" data-act="allocation" aria-expanded="${this._showAllocation}">${esc(t.allocation)}<span>${this._showAllocation?"⌃":"⌄"}</span></button>${this._showAllocation?this._allocation(rows,total):""}</div>
        <div class="section"><button class="section-toggle" data-act="transactions" aria-expanded="${this._showTransactions}">${esc(t.transactions)} · ${esc(d.journal_event_count??0)}<span>${this._showTransactions?"⌃":"⌄"}</span></button>
        ${this._showTransactions?`<div class="metrics compact">${this._metric(t.observed,d.inbox.unique_transactions??0)}${this._metric(t.booked,d.journal_event_count??0)}${this._metric(t.revisions,d.inbox.references_with_revisions??0)}${this._metric(this._lang==="sv"?"Bokförda Revolut X-köp":"Booked Revolut X purchases",d.inbox.booked_revx_purchases??0)}</div>${this._txList()}`:""}</div><div class="section"><div class="import-header"><button class="import-toggle" data-act="imports" aria-expanded="${this._importsOpen}">${this._lang==="sv"?"Import och kursunderlag":"Import and FX evidence"}<span>${this._importsOpen?"⌃":"⌄"}</span></button>${this._importsOpen?this._importTabs("tabs"):""}</div>${this._importsOpen?this._importTabs("body"):""}</div></ha-card>`;
    }
  }
  class MyPortfolioCardEditor extends HTMLElement {
    setConfig(config){
      this._config={...config};
      this.innerHTML=`<label style="display:block;margin:10px 0">Currency <select data-k="currency"><option value="SEK">SEK</option><option value="USD">USD</option></select></label><label style="display:block;margin:10px 0">Language <select data-k="language"><option value="">Automatic</option><option value="sv">Svenska</option><option value="en">English</option></select></label>`;
      this.querySelectorAll("select").forEach(el=>{
        el.value=this._config[el.dataset.k]||(el.dataset.k==="currency"?"SEK":"");
        el.addEventListener("change",()=>{const next={...this._config};if(el.value)next[el.dataset.k]=el.value;else delete next[el.dataset.k];this._config=next;this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:next},bubbles:true,composed:true}));});
      });
    }
  }
  if(!customElements.get("my-portfolio-card-editor"))customElements.define("my-portfolio-card-editor",MyPortfolioCardEditor);
  if(!customElements.get("my-portfolio-card"))customElements.define("my-portfolio-card",MyPortfolioCard);
  window.customCards=window.customCards||[];
  if(!window.customCards.some(x=>x.type==="my-portfolio-card"))window.customCards.push({type:"my-portfolio-card",name:"My Portfolio",description:"Private portfolio overview · "+VERSION,preview:false});
})();
