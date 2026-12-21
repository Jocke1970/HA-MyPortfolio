/* HA-MyPortfolio Premium b11. No third-party scripts or client-side credentials. */
(() => {
  "use strict";
  const VERSION = "2026.12.0b11";
  const PERIODS = ["24H","7D","30D","90D","YTD","1Y","ALL"];
  const ASSET_PERIODS = {"24H":24,"7D":168,"30D":720,"1Y":8760};
  const I18N = {
    sv: {totalResult:"Totalt resultat",unrealizedHoldings:"Orealiserat (innehav)",fxReference:"Historisk marknads-FX, ej faktisk växlingskurs",tradeCoverage:"Tillgänglig handelshistorik · periodtäckning ej verifierad",basisLatest:"Anskaffningspris (senast)",change:"Värdeförändring",priceChange:"Kursförändring",shortHistory:"Ofullständig periodhistorik",coverage:"Observerad period",basis:"Genomsnittligt anskaffningspris",invested:"Anskaffningsvärde",pnl:"Orealiserat",buy:"Köp",sell:"Sälj",scope:"Revolut X · observerat innehav",total:"Portföljvärde",partial:"Värderat delbelopp", cash:"Likvida medel",holdings:"Innehav",performance:"Avkastning",pending:"Bokföring ej verifierad",last:"Saldouppdatering",next:"Nästa manuella uppdatering",ready:"Tillgänglig",refresh:"Uppdatera saldo",loading:"Hämtar portfölj…",error:"Portföljdata kunde inte hämtas",retry:"Försök igen",stale:"Inaktuella saldon",fresh:"Saldo synkroniserat",inactive:"Synk avstängd",unavailable:"Saknas",price:"Kurs",value:"Värde",quantity:"Antal",share:"Andel",risk:"Risk",score:"Market Score",analysis:"Marknadssignal",quote:"Källa",fx:"Valutakurs",closed:"Stängd marknad",small:"Små innehav",allocation:"Fördelning",transactions:"Transaktioner",observed:"Importerade observationer",booked:"Bokförda händelser",revisions:"Ändrade observationer",history:"Portföljutveckling",historyNote:"Observerade värderingar med senast kända innehav. Inte avkastning; historik samlas från installation.",waiting:"Inväntar fler verifierade kurspunkter",marketHistory:"Kursutveckling",marketUnavailable:"Ingen tillgänglig kurshistorik för denna tillgång",noHoldings:"Inga innehav rapporterade",noBalance:"Inväntar saldosynk",unpriced:"Kurs saknas",unmapped:"Tillgång ej kopplad",ambiguous:"Tvetydig kurskälla",staleQuote:"För gammal kurs",missingFx:"Valutakurs saknas",showLow:"Visa små innehav",hideLow:"Dölj små innehav",manualFail:"Saldo kunde inte uppdateras",cashType:"Kontanter",cryptoType:"Krypto",admin:"Kortet kräver HA-administratör",cap:"Nettoinsatt",realized:"Realiserat",unrealized:"Orealiserat",day:"Idag",current:"Marknadsvärde, ej verifierad avkastning",notBooked:"Importkö – observationer kräver granskning"},
    en: {totalResult:"Total result",unrealizedHoldings:"Unrealized (holdings)",fxReference:"Historical market FX, not executed exchange rate",tradeCoverage:"Available trading history · period coverage unverified",basisLatest:"Acquisition price (latest)",change:"Value change",priceChange:"Price change",shortHistory:"Incomplete period history",coverage:"Observed period",basis:"Average acquisition price",invested:"Cost basis",pnl:"Unrealized",buy:"Buy",sell:"Sell",scope:"Revolut X · observed holdings",total:"Portfolio value",partial:"Priced subtotal",cash:"Available cash balance",holdings:"Holdings",performance:"Return",pending:"Journal not verified",last:"Balance updated",next:"Next manual refresh",ready:"Available",refresh:"Refresh balance",loading:"Loading portfolio…",error:"Could not load portfolio data",retry:"Try again",stale:"Stale balances",fresh:"Balance synchronized",inactive:"Sync disabled",unavailable:"Unavailable",price:"Price",value:"Value",quantity:"Quantity",share:"Weight",risk:"Risk",score:"Market Score",analysis:"Market signal",quote:"Source",fx:"Exchange rate",closed:"Market closed",small:"Small holdings",allocation:"Allocation",transactions:"Transactions",observed:"Imported observations",booked:"Booked events",revisions:"Evidence revisions",history:"Portfolio history",historyNote:"Observed values using last known holdings. Not returns; history starts with installation.",waiting:"Waiting for more verified observations",marketHistory:"Price history",marketUnavailable:"No price history available for this asset",noHoldings:"No holdings reported",noBalance:"Waiting for balance sync",unpriced:"Price unavailable",unmapped:"Unmapped asset",ambiguous:"Ambiguous quote",staleQuote:"Stale quote",missingFx:"FX unavailable",showLow:"Show small holdings",hideLow:"Hide small holdings",manualFail:"Balance refresh failed",cashType:"Cash",cryptoType:"Crypto",admin:"Card requires a HA administrator",cap:"Net invested",realized:"Realized",unrealized:"Unrealized",day:"Today",current:"Market value, not verified returns",notBooked:"Inbox – observations require review"}
  };
  const PALETTE = ["#4ed9a2","#61a5fa","#a58cf5","#f8b86b","#ee8aa3","#69c9cf"];
  const SYM = {BTC:"₿",ETH:"Ξ",SOL:"≋",ZKJ:"Z",DOGE:"Ð",PEPE:"P",XRP:"X",ADA:"A",SEK:"kr",USD:"$"};
  const esc = v => String(v ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const numeric = v => v!==null && v!==undefined && v!=="" && Number.isFinite(Number(v));
  const POS="#48dfa0",NEG="#f06674",NEUTRAL="#a2afbf";
  function validPoints(points) {
    return (Array.isArray(points)?points:[]).filter(x=>numeric(x.v)&&Number.isFinite(Date.parse(x.t)))
      .map(x=>({t:Date.parse(x.t),v:Number(x.v)})).sort((a,b)=>a.t-b.t);
  }
  function precision(value,kind){
    if(kind==="equity")return 2;
    if(kind==="cash")return 4;
    const a=Math.abs(Number(value));
    return a>=1?2:a>=0.01?4:8;
  }
  function graph(points, locale, currency, maxGap, timeline=null, labels={},kind="equity") {
    const p=validPoints(points);
    if(p.length<2 || p[0].t===p.at(-1).t) return "";
    const first=p[0].t,last=p.at(-1),lo=Math.min(...p.map(x=>x.v)),hi=Math.max(...p.map(x=>x.v));
    const steps=(timeline||[]).filter(e=>Number.isFinite(Date.parse(e.at))).map(e=>({t:Date.parse(e.at),v:numeric(e.average?.[currency])?Number(e.average[currency]):null,kind:e.kind})).sort((a,b)=>a.t-b.t);
    const refAt=t=>{let v=null;for(const e of steps){if(e.t>t)break;v=e.v;}return v;};
    const refs=[refAt(first),...steps.filter(e=>e.t>=first&&e.t<=last.t).map(e=>e.v)].filter(numeric);
    const minVal=Math.min(lo,...refs),maxVal=Math.max(hi,...refs);
    const pad=Math.max((maxVal-minVal)*.08, Math.abs(maxVal)*.0001, .000000001); const min=minVal-pad,max=maxVal+pad;
    const x=t=>8+(t-first)/(last.t-first)*584, y=v=>9+(max-v)/(max-min)*123;
    const xy=(t,v)=>x(t).toFixed(2)+" "+y(v).toFixed(2);
    const line=(a,b,color)=>`<path d="M${xy(a.t,a.v)} L${xy(b.t,b.v)}" fill="none" stroke="${color}" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linecap="round"/>`;
    const periodColor=last.v>p[0].v?POS:last.v<p[0].v?NEG:NEUTRAL;
    const color=(v,ref)=>ref===null?NEUTRAL:v>ref?POS:v<ref?NEG:NEUTRAL;
    let paths="";
    for(let i=1;i<p.length;i++){
      const a=p[i-1],b=p[i];
      if(b.t<=a.t||b.t-a.t>maxGap)continue;
      if(timeline===null){paths+=line(a,b,periodColor);continue;}
      // Geometric line splits only, never added observed points or inferred trades.
      const cuts=[a.t,...steps.filter(e=>e.t>a.t&&e.t<b.t).map(e=>e.t),b.t];
      const interp=t=>({t,v:a.v+(b.v-a.v)*(t-a.t)/(b.t-a.t)});
      for(let j=1;j<cuts.length;j++){
        const l=interp(cuts[j-1]),r=interp(cuts[j]),ref=refAt(l.t);
        if(ref!==null&&(l.v-ref)*(r.v-ref)<0){
          const cross={t:l.t+(r.t-l.t)*(ref-l.v)/(r.v-l.v),v:ref};
          paths+=line(l,cross,color(l.v,ref))+line(cross,r,color(r.v,ref));
        }else paths+=line(l,r,color((l.v+r.v)/2,ref));
      }
    }
    let references="",markers="";
    const boundaries=[first,...steps.filter(e=>e.t>first&&e.t<last.t).map(e=>e.t),last.t];
    for(let i=1;i<boundaries.length;i++){
      const a=boundaries[i-1],b=boundaries[i],v=refAt(a);
      if(v!==null)references+=`<path d="M${xy(a,v)} L${xy(b,v)}" stroke="${NEUTRAL}" stroke-dasharray="4 4" fill="none" opacity=".8"/>`;
    }
    const money=new Intl.NumberFormat(locale,{style:"currency",currency,maximumFractionDigits:precision(Math.min(Math.abs(lo),Math.abs(hi)),kind)});
    for(const e of steps.filter(e=>e.t>=first&&e.t<=last.t)){
      if(!["buy","sell"].includes(e.kind))continue;
      markers+=`<g><line x1="${x(e.t)}" x2="${x(e.t)}" y1="9" y2="132" stroke="${e.kind==="buy"?POS:NEG}" opacity=".5" stroke-dasharray="2 4"/><text x="${x(e.t)}" y="12" font-size="9" text-anchor="middle" fill="${e.kind==="buy"?POS:NEG}">${e.kind==="buy"?(labels.buy==="Köp"?"K":"B"):"S"}</text><title>${esc((labels[e.kind]||e.kind)+" · "+new Date(e.t).toLocaleString(locale))}</title></g>`;
    }
    const pointColor=v=>timeline===null?periodColor:color(v.v,refAt(v.t));
    return `<div class="chart"><svg viewBox="0 0 600 145" preserveAspectRatio="none" role="img" aria-label="${esc(money.format(lo)+" – "+money.format(hi))}">
      <path d="M8 38H592 M8 79H592 M8 120H592" stroke="currentColor" opacity=".12" stroke-dasharray="3 5"/>
      ${references}${paths}${markers}
      ${p.map(v=>`<circle cx="${x(v.t).toFixed(2)}" cy="${y(v.v).toFixed(2)}" r="1.25" fill="${pointColor(v)}"><title>${esc(new Date(v.t).toLocaleString(locale)+" · "+money.format(v.v))}</title></circle>`).join("")}
      <circle cx="${x(last.t)}" cy="${y(last.v)}" r="3" fill="${pointColor(last)}"/></svg>
      <div class="chart-labels"><span>${esc(new Date(first).toLocaleDateString(locale))}</span><span>${esc(money.format(lo))} – ${esc(money.format(hi))}</span><span>${esc(new Date(last.t).toLocaleDateString(locale))}</span></div></div>`;
  }
  class MyPortfolioCard extends HTMLElement {
    constructor() {
      super(); this.attachShadow({mode:"open"}); this._period="7D"; this._historyGroup="all"; this._assetPeriod="7D";
      this._currency="SEK"; this._expanded=null; this._showSmall=false; this._showAllocation=true; this._showTransactions=false;
      this._filter="all"; this._ppOpen=false; this._ppXml=null; this._ppTimezone="Europe/Stockholm"; this._ppMappings={}; this._ppPreview=null; this._ppBusy=false; this._ppReviewed=false; this._ppMessage="";
      this._revxOpen=false;this._revxPreview=null;this._revxReviewed=false;this._revxBusy=false;this._revxMessage="";
      this._flowOpen=false;this._flowDrafts=new Map();this._flowMessage="";this._flowBusy=false;
      this._importsOpen=false;this._referenceOpen=false;this._referenceDrafts=new Map();this._referenceBusy=false;this._referenceMessage="";this._csvReading=false;this._csvOpen=false;this._csvFiles=[];this._csvNames=[];this._csvPreview=null;this._csvReviewed=false;this._csvBusy=false;this._csvMessage="";this._csvTimezone="Europe/Stockholm";
      this._txPage=null;this._txBusy=false;this._txOffset=0;this._txFilter="all";this._txRequest=0;
      this._assetCharts=new Map(); this._request=0; this._historyRequest=0; this._loading=false;
      this._history=null; this._lastLoad=0; this._data=null; this._error=null; this._manualError=false;
      this.shadowRoot.addEventListener("click", e=>this._click(e));
      this.shadowRoot.addEventListener("change",e=>this._change(e));
      this.shadowRoot.addEventListener("input",e=>{this._flowInput(e);this._referenceInput(e);});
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
      if(!this._timer) this._timer=setInterval(()=>{if(this._hass && !this._loading) this._load();},60000);
      if(this._hass && !this._loading) this._load(); else this._render();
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
      try{
        const d=await this._hass.callApi("GET",`market_insights/local_history?instrument_id=${encodeURIComponent(r.instrument_id)}&currency=${c}&hours=${ASSET_PERIODS[p]}`);
        this._assetCharts.set(key,{at:Date.now(),points:d.points||[]});
      }catch(e){this._assetCharts.set(key,{at:Date.now(),points:[]});}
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
      if(action==="period"&&PERIODS.includes(v)){this._period=v;this._history=null;this._loadHistory();}
      if(action==="assetperiod"&&ASSET_PERIODS[v]){this._assetPeriod=v;this._loadAsset();}
      if(action==="holding"){this._expanded=this._expanded===v?null:v;this._loadAsset();}
      if(action==="small")this._showSmall=!this._showSmall;
      if(action==="allocation")this._showAllocation=!this._showAllocation;
      if(action==="transactions"){this._showTransactions=!this._showTransactions;if(this._showTransactions)this._loadTx(0);}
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
      if(action==="retry")this._load();
      if(action==="filter"){this._filter=v;this._expanded=null;}
      if(action==="pp")this._ppOpen=!this._ppOpen;
      if(action==="pppreview")this._previewPP(false);
      if(action==="ppcommit"&&this._ppReviewed)this._previewPP(true);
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
      if(el.dataset.flow){this._flowInput(e);return;}
      if(el.dataset.reference){this._referenceInput(e);return;}
      if(el.dataset.csv==="files"){
        const files=Array.from(el.files||[]);if(!files.length||this._csvReading||this._csvBusy)return;
        this._resetCsv();this._csvReading=true;this._render();
        try{
          if(files.length>6||files.reduce((n,f)=>n+f.size,0)>512*1024)throw Error();
          const contents=await Promise.all(files.map(f=>f.text()));
          const texts=[...this._csvFiles],names=[...this._csvNames];
          contents.forEach((v,i)=>{if(!texts.includes(v)){texts.push(v);names.push(files[i].name);}});
          if(texts.length>6||new TextEncoder().encode(JSON.stringify(texts)).length>480*1024)throw Error();
          this._csvFiles=texts;this._csvNames=names;
        }catch(e){this._csvMessage=this._lang==="sv"?"Max 6 CSV-filer och 480 KiB sammanlagd JSON-data. Befintliga filer behålls.":"Max 6 CSV files and 480 KiB combined JSON data. Existing files retained.";}
        finally{this._csvReading=false;this._render();}return;
      }
      if(el.dataset.csv==="tz"){this._csvTimezone=el.value;this._csvPreview=null;this._csvReviewed=false;this._render();return;}
      if(el.dataset.csv==="review"){this._csvReviewed=el.checked;this._render();return;}
      if(el.dataset.revx==="review"){this._revxReviewed=el.checked;this._render();return;}
      if(el.dataset.pp==="file"){
        const f=el.files?.[0];this._ppPreview=null;this._ppReviewed=false;this._ppMappings={};this._ppMessage="";
        if(!f||f.size>8*1024*1024){this._ppXml=null;this._ppMessage="Invalid file / för stor fil";this._render();return;}
        this._ppXml=await f.text();this._ppFilename=f.name;this._render();
      }else if(el.dataset.pp==="tz"){this._ppTimezone=el.value;this._ppPreview=null;this._ppReviewed=false;this._render();}
      else if(el.dataset.pp==="map"){if(el.value)this._ppMappings[el.dataset.security]=el.value;else delete this._ppMappings[el.dataset.security];this._ppReviewed=false;this._ppPreview=null;await this._previewPP(false);}
      else if(el.dataset.pp==="review"){this._ppReviewed=el.checked;this._render();}
    }
    async _previewPP(commit){
      if(this._ppBusy||!this._ppXml||!this._hass||commit&&(!this._ppReviewed||!this._ppPreview))return;
      this._ppBusy=true;this._ppMessage="";this._render();
      try{
        const data={xml:this._ppXml,timezone:this._ppTimezone,mappings:this._ppMappings};
        if(commit)data.preview_token=this._ppPreview.preview_token;
        const result=await this._hass.callApi("POST","my_portfolio",{action:commit?"pp_commit":"pp_preview",data});
        if(commit){this._ppMessage=this._lang==="sv"?"Import klar: "+result.new_count+" nya, "+result.duplicate_count+" dubbletter.":"Import complete: "+result.new_count+" new, "+result.duplicate_count+" duplicates.";this._ppPreview=null;this._ppXml=null;this._ppReviewed=false;await this._load();}
        else{this._ppPreview=result;this._ppReviewed=false;}
      }catch(e){this._ppMessage=(this._lang==="sv"?"Import stoppad: ":"Import stopped: ")+this._errorText(e);}
      finally{this._ppBusy=false;this._render();}
    }
    _kind(k){return (this._lang==="sv"?{deposit:"Insättning",withdrawal:"Uttag",buy:"Köp",sell:"Sälj",fee:"Avgift",tax:"Skatt",dividend:"Utdelning",fx:"Valutaväxling",transfer:"Överföring",reversal:"Korrigering",principal:"Belopp",matched:"Matchad",new:"Ny"}:{deposit:"Deposit",withdrawal:"Withdrawal",buy:"Buy",sell:"Sell",fee:"Fee",tax:"Tax",dividend:"Dividend",fx:"Currency exchange",transfer:"Transfer",reversal:"Correction",principal:"Amount",matched:"Matched",new:"New"})[k]||k;}
    _errorText(e){
      const msg=e?.body?.error||e?.message||"Invalid request";
      if(this._lang!=="sv")return msg;
      const translated={"Trading account CSV is required (max 500 transactions)":"Aktiekontoutdrag krävs (max 500 transaktioner)","Unrecognized Revolut CSV format":"Okänt Revolut CSV-format","Only one trading account statement per import":"Välj endast ett aktiekontoutdrag per import","Statement omits existing equity history; export complete period":"Utdraget saknar tidigare bokförd aktiehistorik. Exportera hela perioden.","Review required or statement/journal changed":"Granskning krävs eller underlaget har ändrats. Förhandsgranska igen.","Invalid request":"Ogiltig begäran","Historical FX must be positive and observed within four days before the transaction":"Kursen måste vara positiv och observerad inom fyra dagar före transaktionen.","Existing FX evidence differs; explicit correction required":"Befintligt kursunderlag avviker. Korrigering kräver separat granskning.","Historical FX source reference required":"Källhänvisning krävs."};
      Object.assign(translated,{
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
        "Existing SEK evidence differs; independent review required":"Befintligt SEK-underlag avviker. Separat granskning krävs.",
        "Explicit review required":"Bekräfta granskningen först",
        "No matching Revolut X events":"Inga matchande Revolut X-händelser",
        "Invalid historical FX reference":"Ogiltigt historiskt kursunderlag",
        "Invalid JSON request":"Ogiltig begäran",
        "Journal unavailable or write conflict":"Bokföringen är otillgänglig eller används av annan process"
      });
      return translated[msg]||("Kontrollera underlaget. ("+msg+")");
    }
    _resetCsv(){this._csvPreview=null;this._csvReviewed=false;this._csvMessage="";}
    async _loadTx(offset){
      if(this._txBusy||!this._hass)return;
      this._txBusy=true;const n=++this._txRequest;
      try{const p=await this._hass.callApi("GET",`my_portfolio?view=journal_transactions&offset=${Math.max(0,offset)}&filter=${this._txFilter}`);if(n===this._txRequest){this._txPage=p;this._txOffset=p.offset||0;}}
      catch(e){this._txPage=null;}
      finally{this._txBusy=false;this._render();}
    }
    _txList(){
      const p=this._txPage,sv=this._lang==="sv";
      const names=sv?{all:"Alla",equity:"Aktier",crypto:"Krypto",deposit:"Insättningar",withdrawal:"Uttag"}:{all:"All",equity:"Equity",crypto:"Crypto",deposit:"Deposits",withdrawal:"Withdrawals"};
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
      if(this._csvBusy||this._csvReading||!this._csvFiles.length||!this._hass||commit&&(!this._csvReviewed||!this._csvPreview))return;
      this._csvBusy=true;this._csvMessage="";this._render();
      try{
        const data={files:this._csvFiles,timezone:this._csvTimezone,mappings:{}};
        if(commit){data.preview_token=this._csvPreview.preview_token;data.reviewed=true;}
        const result=await this._hass.callApi("POST","my_portfolio",{action:commit?"revolut_csv_commit":"revolut_csv_preview",data});
        if(commit){this._csvMessage=(this._lang==="sv"?"Import klar: ":"Import complete: ")+result.new_count+" / "+result.matched_count+(result.flow_status==="retry_required"?(this._lang==="sv"?" · Kursunderlag: importera igen":" · FX evidence: retry import"):"");this._csvPreview=null;this._csvFiles=[];this._csvNames=[];await this._load();}
        else this._csvPreview=result;
      }catch(e){this._csvPreview=null;this._csvMessage=(this._lang==="sv"?"Import stoppad: ":"Import blocked: ")+this._errorText(e);}
      finally{this._csvBusy=false;this._csvReviewed=false;this._render();}
    }
    _csvPanel(){
      const sv=this._lang==="sv",p=this._csvPreview;
      return `<div class="section"><button class="section-toggle" data-act="csv" aria-expanded="${this._csvOpen}">Revolut · CSV ${sv?"aktier":"equities"}<span>${this._csvOpen?"⌃":"⌄"}</span></button>
      ${this._csvOpen?`<p class="note">${sv?"Lägg till komplett aktiekontoutdrag och valfria SEK/USD-kontoutdrag. PNL-rapporten bokförs inte på nytt. Endast lokala filer.":"Add a complete trading account statement and optional SEK/USD bank statements. PNL reports are not booked again. Local files only."}</p>
      <label class="refresh filepick">${sv?"Lägg till CSV-filer":"Add CSV files"}<input type="file" accept=".csv,text/csv" multiple data-csv="files" ${this._csvBusy||this._csvReading?"disabled":""}></label>
      <div class="note">${this._csvNames.length} ${sv?"valda filer":"selected files"}</div>
      ${this._csvNames.map((name,i)=>`<div class="filerow"><span>${esc(name)}</span><button class="chip" data-act="csvremove" data-value="${i}" ${this._csvBusy||this._csvReading?"disabled":""}>${sv?"Ta bort":"Remove"}</button></div>`).join("")}
      ${this._csvNames.length?`<button class="chip" data-act="csvclear" ${this._csvBusy||this._csvReading?"disabled":""}>${sv?"Rensa alla":"Clear all"}</button>`:""}
      <label class="import-label">${sv?"Bankutdragets tidszon":"Bank statement timezone"}<select data-csv="tz"><option value="Europe/Stockholm" ${this._csvTimezone==="Europe/Stockholm"?"selected":""}>Europe/Stockholm</option><option value="UTC" ${this._csvTimezone==="UTC"?"selected":""}>UTC</option></select></label>
      <button class="refresh" data-act="csvpreview" ${!this._csvFiles.length||this._csvBusy||this._csvReading?"disabled":""}>${sv?"Förhandsgranska":"Preview"}</button>
      ${p?`<p class="note">${esc(p.account)} · ${p.new_count} ${sv?"nya":"new"} · ${p.matched_count} ${sv?"matchade":"matched"}</p><div class="event-preview">${p.rows.map(r=>`<div><b>${esc(this._date(r.at))} · ${esc(this._kind(r.kind))} ${esc(r.ticker)} · ${esc(this._kind(r.status))}</b><small>${esc(r.amount+" USD"+(r.quantity?" · "+r.quantity:""))}</small></div>`).join("")}</div>
      ${p.flow_matches.map(f=>`<div class="note">${esc(f.usd_amount+" USD ↔ "+f.sek_amount+" SEK · "+f.reference)}</div>`).join("")}
      <label class="import-label"><span><input type="checkbox" data-csv="review" ${this._csvReviewed?"checked":""}> ${sv?"Jag bekräftar rätt konto, komplett historik, matchningar och att Total Amount är faktiskt debiterat/krediterat belopp inklusive avgifter. Avgiftsspecifikation saknas för nya rader.":"I confirm the account, complete history, matches and that Total Amount is actual cash movement including fees. Fee breakdown is absent for new rows."}</span></label>
      <button class="refresh" data-act="csvcommit" ${!this._csvReviewed||this._csvBusy?"disabled":""}>${sv?"Bokför granskad import":"Book reviewed import"}</button>`:""}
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
    _importPanel(){
      const sv=this._lang==="sv",p=this._ppPreview,disabled=this._ppBusy?"disabled":"";
      const summary=p?`<div class="metrics compact">${this._metric(sv?"Nya händelser":"New events",p.new_count)}${this._metric(sv?"Dubbletter":"Duplicates",p.duplicate_count)}${this._metric(sv?"Undantagna konton":"Skipped accounts",p.skipped_accounts)}${this._metric(sv?"Konton i import":"Accounts",p.accounts.length)}</div>
      ${p.securities.map(a=>`<label class="import-label"><b>${esc(a.name)} · ${esc(a.symbol)}</b><small>${esc(a.isin)} · ${esc(a.currency)}</small><select data-pp="map" data-security="${esc(a.id)}" ${disabled}><option value="">${sv?"Ej kopplad – saknar värdering":"Unmapped – no valuation"}</option>${(a.market_candidates||[]).map(id=>`<option value="${esc(id)}" ${this._ppMappings[a.id]===id?"selected":""}>${esc(id)}</option>`).join("")}</select></label>`).join("")}
      <div class="event-preview">${p.events.map(e=>`<div><b>${esc(this._kind(e.kind))} · ${esc(this._date(e.at))}</b><small>${e.postings.map(x=>esc(x.amount+" "+(p.securities.find(a=>"pp:"+a.id===x.asset)?.symbol||x.asset.replace("cash:",""))+" ("+this._kind(x.role)+")")).join(" · ")}</small></div>`).join("")}</div>
      <label class="import-label"><span><input type="checkbox" data-pp="review" ${this._ppReviewed?"checked":""}> ${sv?"Jag har kontrollerat konto, transaktioner, tidszon och eventuell dubbelimport.":"I reviewed the account, transactions, timezone and potential duplicate imports."}</span></label>
      <button class="refresh" data-act="ppcommit" ${!this._ppReviewed||this._ppBusy?"disabled":""}>${sv?"Bokför granskad import":"Book reviewed import"}</button>`:"";
      return `<div class="section"><button class="section-toggle" data-act="pp" aria-expanded="${this._ppOpen}">Portfolio Performance · ${sv?"Import":"Import"}<span>${this._ppOpen?"⌃":"⌄"}</span></button>
      ${this._ppOpen?`<div class="import-panel"><p class="note">${sv?"Importerar separata aktiekonton och deras kontantflöden. Kryptokonton undantas. Historisk SEK-kurs saknas där den inte verifierats.":"Imports isolated equity accounts and their cash flows. Crypto accounts excluded. Historical SEK FX remains unverified."}</p>
      <label class="import-label">XML<input type="file" accept=".xml,text/xml,application/xml" data-pp="file" ${disabled}></label><div class="note">${esc(this._ppXml?this._ppFilename:"")}</div>
      <label class="import-label">${sv?"Tidszon i XML":"XML timezone"}<select data-pp="tz" ${disabled}><option value="Europe/Stockholm" ${this._ppTimezone==="Europe/Stockholm"?"selected":""}>Europe/Stockholm</option><option value="UTC" ${this._ppTimezone==="UTC"?"selected":""}>UTC</option></select></label>
      <button class="refresh" data-act="pppreview" ${!this._ppXml||this._ppBusy?"disabled":""}>${sv?"Förhandsgranska":"Preview"}</button>
      ${this._ppMessage?`<p class="note">${esc(this._ppMessage)}</p>`:""}${summary}</div>`:""}</div>`;
    }
    _chips(list,selected,action){return list.map(x=>`<button class="chip ${x===selected?"active":""}" data-act="${action}" data-value="${esc(x)}" aria-pressed="${x===selected}">${esc(x)}</button>`).join("");}
    _metric(label,value,sign=null){return `<div class="metric"><span>${esc(label)}</span><b class="${numeric(sign)?(Number(sign)>0?"gain":Number(sign)<0?"loss":""):""}">${esc(value)}</b></div>`;}
    _row(r,index){
      const t=this._t,c=this._currency,open=this._expanded===(r.key||r.symbol);
      const reason={missing:t.unpriced,unmapped:t.unmapped,ambiguous:t.ambiguous,stale:t.staleQuote}[r.quote_status]||(!numeric(r.prices[c])?t.missingFx:"");
      const a=r.analysis||{}, signal=["BUY","HOLD","SELL"].includes(a.signal)?a.signal:"";
      const pct=numeric(r.allocation[c])?this._amount(r.allocation[c],1)+"%":"—";
      const plot=this._assetCharts.get(r.instrument_id+":"+c+":"+this._assetPeriod);
      const basis=r.cost_basis?.currencies?.[c];
      const basisText=basis?.market_fx?"≈ ":"";
      const historicalRefs=(r.cost_basis?.timeline||[]).filter(e=>e.fx_reference?.observed_at);
      const histRef=historicalRefs.at(-1)?.fx_reference;
      const chart=plot?.loading?"":graph(plot?.points,this._locale,c,this._assetPeriod==="1Y"?3*3600000:90*60000,r.cost_basis?.timeline||[],t,r.kind);
      return `<div class="holding"><button class="holding-row" data-act="holding" data-value="${esc(r.key||r.symbol)}" aria-expanded="${open}">
        <span class="coin" style="--coin:${PALETTE[index%PALETTE.length]}">${esc(SYM[r.symbol]||r.symbol.slice(0,3))}</span>
        <span class="identity"><b>${esc(r.name)}</b><small>${esc(r.symbol)} · ${esc(this._amount(r.quantity,12))}</small>${(r.origin==="pp"||r.origin==="revstock")?`<small>${esc(r.account||"Revolut")} · ${r.origin==="pp"?"PP":"CSV"}</small>`:""}</span>
        ${signal?`<span class="signal ${signal.toLowerCase()}">${signal}</span>`:""}
        <span class="wideprice"><small>${esc(t.price)}</small><b>${esc(this._money(r.prices[c],r.kind))}</b></span><span class="widescore"><small>${esc(t.score)} / ${esc(t.risk)}</small><b>${esc(numeric(a.market_score)?this._amount(a.market_score,1):"—")} / ${esc(numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}</b></span><span class="rowvalue"><b>${esc(this._money(r.values[c]))}</b><small>${esc(reason||pct)}</small>${numeric(basis?.unrealized)?`<small class="${Number(basis.unrealized)>0?"gain":Number(basis.unrealized)<0?"loss":""}">${esc(basisText+this._money(basis.unrealized))} · ${esc(this._amount(basis.unrealized_pct,2))}%</small>`:""}</span><span class="chev">${open?"⌃":"⌄"}</span>
      </button>${open?`<div class="holding-detail"><div class="metrics compact">
        ${this._metric(t.price,this._money(r.prices[c],r.kind))}${this._metric(t.share,pct)}
        ${this._metric(t.quantity,this._amount(r.quantity,18)+" "+r.symbol)}${this._metric(t.quote,(r.quote_source||t.unavailable)+(r.quote_at?" · "+this._date(r.quote_at):"")+(r.quote_session==="closed"?" · "+t.closed:""))}
        ${this._metric(t.score,numeric(a.market_score)?this._amount(a.market_score,1):"—")}${this._metric(t.risk,numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}
        ${basis&&numeric(basis.average)?this._metric(t.basis,basisText+this._money(basis.average,r.kind))+this._metric(t.invested,basisText+this._money(basis.invested))+this._metric(t.pnl,basisText+this._money(basis.unrealized)):""}
        ${basis?.market_fx&&histRef?this._metric(t.fxReference,"USD/SEK "+this._amount(histRef.rate,6)+" · "+this._date(histRef.observed_at)):""}
        ${r.fx?.[c]?this._metric(t.fx,r.fx[c].base+"/"+r.fx[c].target+" "+this._amount(r.fx[c].rate,6)+" · "+this._date(r.fx[c].observed_at)+(r.fx[c].session==="closed"?" · "+t.closed:"")):""}
        </div>${r.instrument_id?`<div class="section-top"><b>${esc(t.marketHistory)}</b><div class="chips">${this._chips(Object.keys(ASSET_PERIODS),this._assetPeriod,"assetperiod")}</div></div>${this._periodChange(plot?.points,this._assetPeriod,true,r.kind)}${numeric(basis?.average)?`<div class="note"><span class="basis-key"></span>${esc(t.basisLatest)}: ${esc(basisText+this._money(basis.average,r.kind))}${basis.market_fx?" · "+esc(t.fxReference):""}</div>`:""}${chart||`<div class="empty">${esc(plot?.loading?t.loading:t.marketUnavailable)}</div>`}`:""}</div>`:""}</div>`;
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
      .chips{display:flex;flex-wrap:wrap;gap:4px;justify-content:flex-end}.chip{padding:5px 8px;border-radius:8px;background:#233446;color:#aabed0;font-size:12px;white-space:nowrap}.chip.active{background:#285b4c;color:#b8ffe0;font-weight:700}
      .value-label{color:var(--muted);font-size:12px}.hero{font-size:clamp(23px,6vw,36px);font-weight:750;line-height:1.13;letter-spacing:-.7px;margin:4px 0 5px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.subline{font-size:12px;color:#aabed0}.badge{display:inline-flex;font-size:11px;color:#b7f9d6;background:#214a3b;padding:4px 8px;border-radius:8px;white-space:nowrap}.badge.warn{color:#ffd694;background:#5a4328}
      .metrics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:13px 0}.metric{background:#1b2b3c;border:1px solid #2b3d50;border-radius:10px;padding:8px 10px;min-width:0}.metric span{display:block;color:#a0b0be;font-size:11px}.metric b{display:block;font-size:14px;overflow-wrap:anywhere;margin-top:3px;font-variant-numeric:tabular-nums}.compact{margin:8px 0}
      .section{border-top:1px solid #293d50;padding-top:12px;margin-top:13px}.section-top{justify-content:space-between;margin:0 0 9px;flex-wrap:wrap}.section-top b{font-size:14px}.section-toggle{display:flex;justify-content:space-between;align-items:center;width:100%;padding:0;text-align:left;font-weight:700;font-size:14px}
      .chart{margin:5px 0 8px}.chart svg{width:100%;height:130px;overflow:visible}.chart-labels{display:flex;justify-content:space-between;gap:6px;color:var(--muted);font-size:10px}.empty{padding:18px 8px;text-align:center;border-radius:10px;background:#142332;color:var(--muted);font-size:12px}
      .holding{border-bottom:1px solid #293d50}.holding:last-child{border-bottom:0}.holding-row{width:100%;padding:9px 0;text-align:left}.coin{width:34px;height:34px;flex:none;border-radius:50%;display:grid;place-items:center;background:color-mix(in srgb,var(--coin) 22%,#142333);color:var(--coin);font-weight:800;font-size:15px}.identity{flex:1;min-width:0}.identity b,.rowvalue b{display:block;font-size:13px;overflow-wrap:anywhere}.identity small,.rowvalue small{display:block;line-height:1.35}.rowvalue{text-align:right;max-width:48%;font-variant-numeric:tabular-nums}.chev{color:var(--muted);font-size:15px}.holding-detail{background:#132231;border-radius:10px;padding:8px 10px;margin-bottom:8px}.signal{font-size:10px;font-weight:800;border-radius:5px;padding:4px 6px}.buy{background:#1f7450;color:white}.sell{background:#a63d4d;color:white}.hold{background:#516173;color:white}
      .allocation-bar{height:13px;display:flex;overflow:hidden;border-radius:7px;background:#233446;margin:12px 0}.allocation-bar span{height:100%}.allocation-list{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.allocation-list div{display:flex;align-items:center;gap:6px;min-width:0;font-size:12px}.allocation-list i{height:8px;width:8px;border-radius:50%;flex:none}.allocation-list b{margin-left:auto}.footer{justify-content:space-between;font-size:11px;color:var(--muted);flex-wrap:wrap;margin-top:10px}.refresh{border-radius:8px;background:#26473f;padding:7px 10px;color:#bbf6d8;font-size:12px}.note{font-size:11px;color:var(--muted);line-height:1.4;margin:5px 0 0}.error{color:#ffb19a}.retry{background:#294359;padding:8px 12px;border-radius:8px;margin-top:8px}.small{width:100%;text-align:left;padding:9px 0;color:#aabed0;font-size:12px}.warning{color:#ffd694}
      .filepick{display:inline-flex;position:relative;cursor:pointer;overflow:hidden}.filepick:focus-within{outline:2px solid #9af4c8}.filepick input{position:absolute;inset:0;opacity:0;cursor:pointer;width:100%}.filerow{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:6px 0;font-size:12px;overflow-wrap:anywhere}.txchips{margin:8px 0;flex-wrap:wrap}.txlist{max-height:420px}.basis-key{display:inline-block;width:25px;border-top:2px dashed #a2afbf;margin-right:6px;vertical-align:middle}.import-label input[type=text]{min-width:0;background:#213449;color:#e9f1fb;padding:8px;border:1px solid #3a526a;border-radius:8px}.gain{color:#48dfa0!important}.loss{color:#f06674!important}.period-change{display:flex;flex-direction:column;gap:3px;margin:6px 0}.period-change small{color:var(--muted);font-size:11px}.wideprice,.widescore{display:none}.import-panel{padding-top:10px}.import-label{display:grid;gap:4px;margin:9px 0;font-size:12px}.import-label input[type=file],.import-label select{max-width:100%;background:#213449;color:#e9f1fb;padding:8px;border:1px solid #3a526a;border-radius:8px}.event-preview{max-height:260px;overflow:auto}.event-preview div{border-bottom:1px solid #293d50;padding:7px}.event-preview b,.event-preview small{display:block}
      @container (min-width:700px){ha-card{padding:22px;max-width:1400px;margin:auto}.metrics:not(.compact){grid-template-columns:repeat(5,minmax(0,1fr))}.chart svg{height:220px}.holding-row{gap:16px}.wideprice,.widescore{display:block;text-align:right;flex:0 0 135px}.wideprice b,.widescore b{display:block;font-size:14px}.rowvalue{min-width:145px}.allocation-list{grid-template-columns:repeat(4,minmax(0,1fr))}.holding-detail .metrics{grid-template-columns:repeat(3,minmax(0,1fr))}.import-panel{max-width:850px}.chart-labels{font-size:12px}}
      @media(max-width:400px){ha-card{padding:12px}.chip{padding:4px 6px;font-size:11px}.header img{width:34px;height:34px}.chart svg{height:112px}.rowvalue b{font-size:12px}.signal{font-size:9px;padding:3px 4px}.holding-row{gap:5px}}
      </style>`;
      const header=`<div class="header"><img src="/my_portfolio/brand.png" alt=""><div class="title"><strong>My Portfolio</strong><small>${esc(d?.scope==="combined"?(this._lang==="sv"?"Aktier · Revolut X":"Equities · Revolut X"):t.scope)}</small></div><div class="chips">${this._chips(["SEK","USD"],c,"currency")}</div></div>`;
      if(!d){this.shadowRoot.innerHTML=css+`<ha-card>${header}<div class="empty ${this._error?"error":""}">${esc(this._error||t.loading)}${this._error?`<br><button class="retry" data-act="retry">${esc(t.retry)}</button>`:""}</div></ha-card>`;return;}
      const total=d.totals[c],s=d.status||{}, rows=[...d.holdings].sort((a,b)=>(numeric(b.values[c])?Number(b.values[c]):-Infinity)-(numeric(a.values[c])?Number(a.values[c]):-Infinity));
      const visible=rows.filter(r=>this._filter==="all"||r.kind===this._filter);
      const small=visible.filter(r=>numeric(r.allocation[c])&&Number(r.allocation[c])<2),main=visible.filter(r=>!small.includes(r));
      const history=this._history;
      const historyPoints=history&&(!history.scope||history.scope===d.scope)&&(!history.currency||history.currency===c)&&(!history.period||history.period===this._period)&&((history.group||"all")===this._historyGroup)?history.points:[];
      const chart=graph(historyPoints,this._locale,c,45*60000);
      const status=!s.revx_enabled?t.inactive:d.balances_stale?t.stale:t.fresh;
      const value=total.complete?total.value:total.priced_subtotal;
      const perf=d.performance_summary?.[c]||{};
      const pmoney=(v,approx)=>numeric(v)?(approx?"≈ ":"")+this._money(v):"—";
      const coverage=perf.security_count!==undefined?` · ${perf.basis_count}/${perf.security_count} ${this._lang==="sv"?"anskaffningsvärden":"cost bases"} · ${perf.net_flow_count}/${perf.flow_count} ${this._lang==="sv"?"kapitalflöden":"cash flows"}`:"";
      this.shadowRoot.innerHTML=css+`<ha-card>${header}
        <div class="section-top"><span class="value-label">${esc(total.complete?t.total:t.partial)}</span><span class="badge ${d.balances_stale?"warn":""}">${esc(status)}</span></div>
        <div class="hero">${esc(this._money(value))}</div>${this._historyGroup==="all"?this._periodChange(historyPoints,this._period):""}<div class="subline">${esc(t.current)}${!total.complete?` · ${total.priced_count}/${total.holding_count}`:""}</div>
        <div class="metrics">${this._metric(t.cash,this._money(total.cash))}${this._metric(t.holdings,String(rows.length))}
        ${this._metric(t.cap,pmoney(perf.net_invested,perf.net_market_fx))}${this._metric(t.unrealizedHoldings,pmoney(perf.unrealized_holdings,perf.unrealized_market_fx),perf.unrealized_holdings)}${this._metric(t.totalResult,pmoney(perf.total_result,perf.total_market_fx)+(numeric(perf.total_result_pct)?" ("+(Number(perf.total_result_pct)>0?"+":"")+this._amount(perf.total_result_pct,2)+" %)":""),perf.total_result)}</div><div class="note">${esc((perf.cash_flow_complete? (this._lang==="sv"?"Baserat på importerad aktiedepå och avstämd krypto":"Based on imported equity account and reconciled crypto"):t.pending)+coverage+(perf.market_fx?" · "+t.fxReference:"")+(numeric(perf.total_result_pct)?(this._lang==="sv"?" · Resultat/nettoinsatt, ej TWR":" · Result/net invested, not TWR"):""))}</div>
        <div class="footer"><span>${esc(t.last)}: ${esc(this._date(d.balance_as_of))}</span><button class="refresh" data-act="manual" ${(!s.manual_balance_available||this._manualPending)?"disabled":""}>${esc(t.refresh)}</button></div>
        <div class="note">${esc(t.next)}: ${esc(s.manual_balance_available?t.ready:this._date(s.next_manual_balance_poll))}</div>${this._manualError?`<div class="note error">${esc(t.manualFail)}</div>`:""}
        <div class="section"><div class="section-top"><b>${esc(t.history)}</b><div class="chips">${this._chips(PERIODS,this._period,"period")}</div></div>
        <div class="chips">${["all","equity","crypto"].map(k=>`<button class="chip ${this._historyGroup===k?"active":""}" data-act="historygroup" data-value="${k}" aria-pressed="${this._historyGroup===k}">${esc((this._lang==="sv"?{all:"Allt",equity:"Aktier inkl. kontanter",crypto:"Krypto"}:{all:"All",equity:"Equity incl. cash",crypto:"Crypto"})[k])}</button>`).join("")}</div>${this._historyGroup!=="all"?this._periodChange(historyPoints,this._period):""}${chart||`<div class="empty">${esc(t.waiting)}</div>`}<p class="note">${esc(t.historyNote)} ${this._historyGroup==="crypto"?(this._lang==="sv"?"Revolut X inklusive eventuella kontanter.":"Revolut X including any cash."):""}</p></div>
        <div class="section"><div class="section-top"><b>${esc(t.holdings)} · ${visible.length}</b><div class="chips">${["all","equity","crypto","cash"].map(k=>`<button class="chip ${this._filter===k?"active":""}" data-act="filter" data-value="${k}">${esc((this._lang==="sv"?{all:"Alla",equity:"Aktier",crypto:"Krypto",cash:"Kontanter"}:{all:"All",equity:"Equity",crypto:"Crypto",cash:"Cash"})[k])}</button>`).join("")}</div></div>
        ${visible.length?main.map(r=>this._row(r,rows.indexOf(r))).join(""):`<div class="empty">${esc(d.balances_available?t.noHoldings:t.noBalance)}</div>`}
        ${small.length?`<button class="small" data-act="small" aria-expanded="${this._showSmall}">${this._showSmall?"⌃":"⌄"} ${esc(t.small)} (${small.length})</button>${this._showSmall?small.map(r=>this._row(r,rows.indexOf(r))).join(""):""}`:""}</div>
        <div class="section"><button class="section-toggle" data-act="allocation" aria-expanded="${this._showAllocation}">${esc(t.allocation)}<span>${this._showAllocation?"⌃":"⌄"}</span></button>${this._showAllocation?this._allocation(rows,total):""}</div>
        <div class="section"><button class="section-toggle" data-act="transactions" aria-expanded="${this._showTransactions}">${esc(t.transactions)} · ${esc(d.journal_event_count??0)}<span>${this._showTransactions?"⌃":"⌄"}</span></button>
        ${this._showTransactions?`<div class="metrics compact">${this._metric(t.observed,d.inbox.unique_transactions??0)}${this._metric(t.booked,d.journal_event_count??0)}${this._metric(t.revisions,d.inbox.references_with_revisions??0)}${this._metric(this._lang==="sv"?"Bokförda Revolut X-köp":"Booked Revolut X purchases",d.inbox.booked_revx_purchases??0)}</div>${this._txList()}`:""}</div><div class="section"><button class="section-toggle" data-act="imports" aria-expanded="${this._importsOpen}">${this._lang==="sv"?"Import och kursunderlag":"Import and FX evidence"}<span>${this._importsOpen?"⌃":"⌄"}</span></button>${this._importsOpen?this._flowPanel()+this._referencePanel()+this._revxPanel()+this._csvPanel()+this._importPanel():""}</div></ha-card>`;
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
