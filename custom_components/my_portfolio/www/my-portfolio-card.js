/* HA-MyPortfolio Premium b6. No third-party scripts or client-side credentials. */
(() => {
  "use strict";
  const VERSION = "2026.12.0b6";
  const PERIODS = ["24H","7D","30D","90D","YTD","1Y","ALL"];
  const ASSET_PERIODS = {"24H":24,"7D":168,"30D":720,"1Y":8760};
  const I18N = {
    sv: {scope:"Revolut X · observerat innehav",total:"Portföljvärde",partial:"Värderat delbelopp", cash:"Likvida medel",holdings:"Innehav",performance:"Avkastning",pending:"Bokföring ej verifierad",last:"Saldouppdatering",next:"Nästa manuella uppdatering",ready:"Tillgänglig",refresh:"Uppdatera saldo",loading:"Hämtar portfölj…",error:"Portföljdata kunde inte hämtas",retry:"Försök igen",stale:"Inaktuella saldon",fresh:"Saldo synkroniserat",inactive:"Synk avstängd",unavailable:"Saknas",price:"Kurs",value:"Värde",quantity:"Antal",share:"Andel",risk:"Risk",score:"Market Score",analysis:"Marknadssignal",quote:"Källa",fx:"Valutakurs",closed:"Stängd marknad",small:"Små innehav",allocation:"Fördelning",transactions:"Transaktioner",observed:"Importerade observationer",booked:"Bokförda händelser",revisions:"Ändrade observationer",history:"Portföljutveckling",historyNote:"Observerade värderingar med senast kända innehav. Inte avkastning; historik samlas från installation.",waiting:"Inväntar fler verifierade kurspunkter",marketHistory:"Kursutveckling",marketUnavailable:"Ingen tillgänglig kurshistorik för denna tillgång",noHoldings:"Inga innehav rapporterade",noBalance:"Inväntar saldosynk",unpriced:"Kurs saknas",unmapped:"Tillgång ej kopplad",ambiguous:"Tvetydig kurskälla",staleQuote:"För gammal kurs",missingFx:"Valutakurs saknas",showLow:"Visa små innehav",hideLow:"Dölj små innehav",manualFail:"Saldo kunde inte uppdateras",cashType:"Kontanter",cryptoType:"Krypto",admin:"Kortet kräver HA-administratör",cap:"Nettoinsatt",realized:"Realiserat",unrealized:"Orealiserat",day:"Idag",current:"Marknadsvärde, ej verifierad avkastning",notBooked:"Importkö – ej bokfört"},
    en: {scope:"Revolut X · observed holdings",total:"Portfolio value",partial:"Priced subtotal",cash:"Available cash balance",holdings:"Holdings",performance:"Return",pending:"Journal not verified",last:"Balance updated",next:"Next manual refresh",ready:"Available",refresh:"Refresh balance",loading:"Loading portfolio…",error:"Could not load portfolio data",retry:"Try again",stale:"Stale balances",fresh:"Balance synchronized",inactive:"Sync disabled",unavailable:"Unavailable",price:"Price",value:"Value",quantity:"Quantity",share:"Weight",risk:"Risk",score:"Market Score",analysis:"Market signal",quote:"Source",fx:"Exchange rate",closed:"Market closed",small:"Small holdings",allocation:"Allocation",transactions:"Transactions",observed:"Imported observations",booked:"Booked events",revisions:"Evidence revisions",history:"Portfolio history",historyNote:"Observed values using last known holdings. Not returns; history starts with installation.",waiting:"Waiting for more verified observations",marketHistory:"Price history",marketUnavailable:"No price history available for this asset",noHoldings:"No holdings reported",noBalance:"Waiting for balance sync",unpriced:"Price unavailable",unmapped:"Unmapped asset",ambiguous:"Ambiguous quote",staleQuote:"Stale quote",missingFx:"FX unavailable",showLow:"Show small holdings",hideLow:"Hide small holdings",manualFail:"Balance refresh failed",cashType:"Cash",cryptoType:"Crypto",admin:"Card requires a HA administrator",cap:"Net invested",realized:"Realized",unrealized:"Unrealized",day:"Today",current:"Market value, not verified returns",notBooked:"Inbox – not booked"}
  };
  const PALETTE = ["#4ed9a2","#61a5fa","#a58cf5","#f8b86b","#ee8aa3","#69c9cf"];
  const SYM = {BTC:"₿",ETH:"Ξ",SOL:"≋",ZKJ:"Z",DOGE:"Ð",PEPE:"P",XRP:"X",ADA:"A",SEK:"kr",USD:"$"};
  const esc = v => String(v ?? "").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const numeric = v => v!==null && v!==undefined && v!=="" && Number.isFinite(Number(v));
  function graph(points, locale, currency, maxGap) {
    const p=(Array.isArray(points)?points:[]).filter(x=>numeric(x.v)&&Number.isFinite(Date.parse(x.t)))
      .map(x=>({t:Date.parse(x.t),v:Number(x.v)})).sort((a,b)=>a.t-b.t);
    if(p.length<2 || p[0].t===p[p.length-1].t) return "";
    const lo=Math.min(...p.map(x=>x.v)),hi=Math.max(...p.map(x=>x.v));
    const pad=Math.max((hi-lo)*.08, Math.abs(hi)*.0001, .000000001); const min=lo-pad,max=hi+pad;
    const x=t=>8+(t-p[0].t)/(p.at(-1).t-p[0].t)*584, y=v=>9+(max-v)/(max-min)*123;
    let path=""; p.forEach((v,i)=>{path+=(i===0||v.t-p[i-1].t>maxGap?"M":"L")+x(v.t).toFixed(2)+" "+y(v.v).toFixed(2)+" ";});
    const money=new Intl.NumberFormat(locale,{style:"currency",currency,maximumFractionDigits:8});
    const last=p.at(-1);
    return `<div class="chart"><svg viewBox="0 0 600 145" preserveAspectRatio="none" role="img" aria-label="${esc(money.format(lo)+" – "+money.format(hi))}">
      <path d="M8 38H592 M8 79H592 M8 120H592" stroke="currentColor" opacity=".12" stroke-dasharray="3 5"/>
      <path d="${path}" fill="none" stroke="#48dfa0" stroke-width="2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>
      ${p.map(v=>`<circle cx="${x(v.t).toFixed(2)}" cy="${y(v.v).toFixed(2)}" r="1.25" fill="#48dfa0"><title>${esc(new Date(v.t).toLocaleString(locale)+" · "+money.format(v.v))}</title></circle>`).join("")}
      <circle cx="${x(last.t)}" cy="${y(last.v)}" r="3" fill="#48dfa0"/></svg>
      <div class="chart-labels"><span>${esc(new Date(p[0].t).toLocaleDateString(locale))}</span><span>${esc(money.format(lo))} – ${esc(money.format(hi))}</span><span>${esc(new Date(last.t).toLocaleDateString(locale))}</span></div></div>`;
  }
  class MyPortfolioCard extends HTMLElement {
    constructor() {
      super(); this.attachShadow({mode:"open"}); this._period="7D"; this._assetPeriod="7D";
      this._currency="SEK"; this._expanded=null; this._showSmall=false; this._showAllocation=true; this._showTransactions=false;
      this._filter="all"; this._ppOpen=false; this._ppXml=null; this._ppTimezone="Europe/Stockholm"; this._ppMappings={}; this._ppPreview=null; this._ppBusy=false; this._ppReviewed=false; this._ppMessage="";
      this._assetCharts=new Map(); this._request=0; this._historyRequest=0; this._loading=false;
      this._history=null; this._lastLoad=0; this._data=null; this._error=null; this._manualError=false;
      this.shadowRoot.addEventListener("click", e=>this._click(e));
      this.shadowRoot.addEventListener("change",e=>this._change(e));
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
    _money(v,price=false){return numeric(v)?new Intl.NumberFormat(this._locale,{style:"currency",currency:this._currency,minimumFractionDigits:2,maximumFractionDigits:price?8:2}).format(Number(v)):"—";}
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
        this._loadHistory();
      }catch(e){if(n===this._request){this._error=this._t.error;this._data=null;}}
      finally{if(n===this._request){this._loading=false;this._render();}}
    }
    async _loadHistory(){
      if(!this._hass||!this.isConnected)return;
      const n=++this._historyRequest, p=this._period,c=this._currency;
      try{
        const d=await this._hass.callApi("GET",`my_portfolio?view=valuation_history&period=${p}&currency=${c}`);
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
      if(action==="period"&&PERIODS.includes(v)){this._period=v;this._history=null;this._loadHistory();}
      if(action==="assetperiod"&&ASSET_PERIODS[v]){this._assetPeriod=v;this._loadAsset();}
      if(action==="holding"){this._expanded=this._expanded===v?null:v;this._loadAsset();}
      if(action==="small")this._showSmall=!this._showSmall;
      if(action==="allocation")this._showAllocation=!this._showAllocation;
      if(action==="transactions")this._showTransactions=!this._showTransactions;
      if(action==="retry")this._load();
      if(action==="filter"){this._filter=v;this._expanded=null;}
      if(action==="pp")this._ppOpen=!this._ppOpen;
      if(action==="pppreview")this._previewPP(false);
      if(action==="ppcommit"&&this._ppReviewed)this._previewPP(true);
      if(action==="manual")this._manual();
      this._render();
    }
    async _change(e){
      const el=e.target;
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
      }catch(e){this._ppMessage=(this._lang==="sv"?"Import stoppad: ":"Import stopped: ")+(e?.body?.error||e?.message||"Invalid request");}
      finally{this._ppBusy=false;this._render();}
    }
    _importPanel(){
      const sv=this._lang==="sv",p=this._ppPreview,disabled=this._ppBusy?"disabled":"";
      const summary=p?`<div class="metrics compact">${this._metric(sv?"Nya händelser":"New events",p.new_count)}${this._metric(sv?"Dubbletter":"Duplicates",p.duplicate_count)}${this._metric(sv?"Undantagna konton":"Skipped accounts",p.skipped_accounts)}${this._metric(sv?"Konton i import":"Accounts",p.accounts.length)}</div>
      ${p.securities.map(a=>`<label class="import-label"><b>${esc(a.name)} · ${esc(a.symbol)}</b><small>${esc(a.isin)} · ${esc(a.currency)}</small><select data-pp="map" data-security="${esc(a.id)}" ${disabled}><option value="">${sv?"Ej kopplad – saknar värdering":"Unmapped – no valuation"}</option>${(a.market_candidates||[]).map(id=>`<option value="${esc(id)}" ${this._ppMappings[a.id]===id?"selected":""}>${esc(id)}</option>`).join("")}</select></label>`).join("")}
      <div class="event-preview">${p.events.map(e=>`<div><b>${esc(e.kind)} · ${esc(this._date(e.at))}</b><small>${e.postings.map(x=>esc(x.amount+" "+(p.securities.find(a=>"pp:"+a.id===x.asset)?.symbol||x.asset.replace("cash:",""))+" ("+x.role+")")).join(" · ")}</small></div>`).join("")}</div>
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
    _metric(label,value){return `<div class="metric"><span>${esc(label)}</span><b>${esc(value)}</b></div>`;}
    _row(r,index){
      const t=this._t,c=this._currency,open=this._expanded===(r.key||r.symbol);
      const reason={missing:t.unpriced,unmapped:t.unmapped,ambiguous:t.ambiguous,stale:t.staleQuote}[r.quote_status]||(!numeric(r.prices[c])?t.missingFx:"");
      const a=r.analysis||{}, signal=["BUY","HOLD","SELL"].includes(a.signal)?a.signal:"";
      const pct=numeric(r.allocation[c])?this._amount(r.allocation[c],1)+"%":"—";
      const plot=this._assetCharts.get(r.instrument_id+":"+c+":"+this._assetPeriod);
      const chart=plot?.loading?"":graph(plot?.points,this._locale,c,this._assetPeriod==="1Y"?3*3600000:90*60000);
      return `<div class="holding"><button class="holding-row" data-act="holding" data-value="${esc(r.key||r.symbol)}" aria-expanded="${open}">
        <span class="coin" style="--coin:${PALETTE[index%PALETTE.length]}">${esc(SYM[r.symbol]||r.symbol.slice(0,3))}</span>
        <span class="identity"><b>${esc(r.name)}</b><small>${esc(r.symbol)} · ${esc(this._amount(r.quantity,12))}</small>${r.origin==="pp"?`<small>${esc(r.account||"PP")} · PP</small>`:""}</span>
        ${signal?`<span class="signal ${signal.toLowerCase()}">${signal}</span>`:""}
        <span class="wideprice"><small>${esc(t.price)}</small><b>${esc(this._money(r.prices[c],true))}</b></span><span class="widescore"><small>${esc(t.score)} / ${esc(t.risk)}</small><b>${esc(numeric(a.market_score)?this._amount(a.market_score,1):"—")} / ${esc(numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}</b></span><span class="rowvalue"><b>${esc(this._money(r.values[c]))}</b><small>${esc(reason||pct)}</small></span><span class="chev">${open?"⌃":"⌄"}</span>
      </button>${open?`<div class="holding-detail"><div class="metrics compact">
        ${this._metric(t.price,this._money(r.prices[c],true))}${this._metric(t.share,pct)}
        ${this._metric(t.quantity,this._amount(r.quantity,18)+" "+r.symbol)}${this._metric(t.quote,(r.quote_source||t.unavailable)+(r.quote_at?" · "+this._date(r.quote_at):"")+(r.quote_session==="closed"?" · "+t.closed:""))}
        ${this._metric(t.score,numeric(a.market_score)?this._amount(a.market_score,1):"—")}${this._metric(t.risk,numeric(a.risk_score)?this._amount(a.risk_score,1):"—")}
        ${r.fx?.[c]?this._metric(t.fx,r.fx[c].base+"/"+r.fx[c].target+" "+this._amount(r.fx[c].rate,6)+" · "+this._date(r.fx[c].observed_at)+(r.fx[c].session==="closed"?" · "+t.closed:"")):""}
        </div>${r.instrument_id?`<div class="section-top"><b>${esc(t.marketHistory)}</b><div class="chips">${this._chips(Object.keys(ASSET_PERIODS),this._assetPeriod,"assetperiod")}</div></div>${chart||`<div class="empty">${esc(plot?.loading?t.loading:t.marketUnavailable)}</div>`}`:""}</div>`:""}</div>`;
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
      .wideprice,.widescore{display:none}.import-panel{padding-top:10px}.import-label{display:grid;gap:4px;margin:9px 0;font-size:12px}.import-label input[type=file],.import-label select{max-width:100%;background:#213449;color:#e9f1fb;padding:8px;border:1px solid #3a526a;border-radius:8px}.event-preview{max-height:260px;overflow:auto}.event-preview div{border-bottom:1px solid #293d50;padding:7px}.event-preview b,.event-preview small{display:block}
      @container (min-width:700px){ha-card{padding:22px;max-width:1400px;margin:auto}.metrics:not(.compact){grid-template-columns:repeat(4,minmax(0,1fr))}.chart svg{height:220px}.holding-row{gap:16px}.wideprice,.widescore{display:block;text-align:right;flex:0 0 135px}.wideprice b,.widescore b{display:block;font-size:14px}.rowvalue{min-width:145px}.allocation-list{grid-template-columns:repeat(4,minmax(0,1fr))}.holding-detail .metrics{grid-template-columns:repeat(3,minmax(0,1fr))}.import-panel{max-width:850px}.chart-labels{font-size:12px}}
      @media(max-width:400px){ha-card{padding:12px}.chip{padding:4px 6px;font-size:11px}.header img{width:34px;height:34px}.chart svg{height:112px}.rowvalue b{font-size:12px}.signal{font-size:9px;padding:3px 4px}.holding-row{gap:5px}}
      </style>`;
      const header=`<div class="header"><img src="/my_portfolio/brand.png" alt=""><div class="title"><strong>My Portfolio</strong><small>${esc(d?.scope==="combined"?(this._lang==="sv"?"Aktier · Revolut X":"Equities · Revolut X"):t.scope)}</small></div><div class="chips">${this._chips(["SEK","USD"],c,"currency")}</div></div>`;
      if(!d){this.shadowRoot.innerHTML=css+`<ha-card>${header}<div class="empty ${this._error?"error":""}">${esc(this._error||t.loading)}${this._error?`<br><button class="retry" data-act="retry">${esc(t.retry)}</button>`:""}</div></ha-card>`;return;}
      const total=d.totals[c],s=d.status||{}, rows=[...d.holdings].sort((a,b)=>(numeric(b.values[c])?Number(b.values[c]):-Infinity)-(numeric(a.values[c])?Number(a.values[c]):-Infinity));
      const visible=rows.filter(r=>this._filter==="all"||r.kind===this._filter);
      const small=visible.filter(r=>numeric(r.allocation[c])&&Number(r.allocation[c])<2),main=visible.filter(r=>!small.includes(r));
      const chart=graph(this._history?.points,this._locale,c,45*60000);
      const status=!s.revx_enabled?t.inactive:d.balances_stale?t.stale:t.fresh;
      const value=total.complete?total.value:total.priced_subtotal;
      this.shadowRoot.innerHTML=css+`<ha-card>${header}
        <div class="section-top"><span class="value-label">${esc(total.complete?t.total:t.partial)}</span><span class="badge ${d.balances_stale?"warn":""}">${esc(status)}</span></div>
        <div class="hero">${esc(this._money(value))}</div><div class="subline">${esc(t.current)}${!total.complete?` · ${total.priced_count}/${total.holding_count}`:""}</div>
        <div class="metrics">${this._metric(t.cash,this._money(total.cash))}${this._metric(t.holdings,String(rows.length))}
        ${this._metric(t.cap,"—")}${this._metric(t.performance,"—")}</div><div class="note">${esc(t.pending)}</div>
        <div class="footer"><span>${esc(t.last)}: ${esc(this._date(d.balance_as_of))}</span><button class="refresh" data-act="manual" ${(!s.manual_balance_available||this._manualPending)?"disabled":""}>${esc(t.refresh)}</button></div>
        <div class="note">${esc(t.next)}: ${esc(s.manual_balance_available?t.ready:this._date(s.next_manual_balance_poll))}</div>${this._manualError?`<div class="note error">${esc(t.manualFail)}</div>`:""}
        <div class="section"><div class="section-top"><b>${esc(t.history)}</b><div class="chips">${this._chips(PERIODS,this._period,"period")}</div></div>
        ${chart||`<div class="empty">${esc(t.waiting)}</div>`}<p class="note">${esc(t.historyNote)}</p></div>
        <div class="section"><div class="section-top"><b>${esc(t.holdings)} · ${visible.length}</b><div class="chips">${["all","equity","crypto","cash"].map(k=>`<button class="chip ${this._filter===k?"active":""}" data-act="filter" data-value="${k}">${esc((this._lang==="sv"?{all:"Alla",equity:"Aktier",crypto:"Krypto",cash:"Kontanter"}:{all:"All",equity:"Equity",crypto:"Crypto",cash:"Cash"})[k])}</button>`).join("")}</div></div>
        ${visible.length?main.map(r=>this._row(r,rows.indexOf(r))).join(""):`<div class="empty">${esc(d.balances_available?t.noHoldings:t.noBalance)}</div>`}
        ${small.length?`<button class="small" data-act="small" aria-expanded="${this._showSmall}">${this._showSmall?"⌃":"⌄"} ${esc(t.small)} (${small.length})</button>${this._showSmall?small.map(r=>this._row(r,rows.indexOf(r))).join(""):""}`:""}</div>
        <div class="section"><button class="section-toggle" data-act="allocation" aria-expanded="${this._showAllocation}">${esc(t.allocation)}<span>${this._showAllocation?"⌃":"⌄"}</span></button>${this._showAllocation?this._allocation(rows,total):""}</div>
        <div class="section"><button class="section-toggle" data-act="transactions" aria-expanded="${this._showTransactions}">${esc(t.transactions)} · ${esc(d.inbox.unique_transactions??0)}<span>${this._showTransactions?"⌃":"⌄"}</span></button>
        ${this._showTransactions?`<div class="metrics compact">${this._metric(t.observed,d.inbox.unique_transactions??0)}${this._metric(t.booked,d.journal_event_count??0)}${this._metric(t.revisions,d.inbox.references_with_revisions??0)}</div><p class="note">${esc(t.notBooked)}</p>`:""}</div>${this._importPanel()}</ha-card>`;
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
