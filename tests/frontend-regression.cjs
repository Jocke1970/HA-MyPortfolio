const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const registry=new Map();
class Element {
  constructor(){this.isConnected=true;}
  attachShadow(){this.shadowRoot={innerHTML:"",addEventListener(){}};}
}
class Clock extends Date { static now(){return Date.parse("2026-01-02T00:00:00Z");} }
const context={HTMLElement:Element,customElements:{get:k=>registry.get(k),define:(k,v)=>registry.set(k,v)},window:{},setInterval:()=>1,clearInterval(){},Intl,TextEncoder,TextDecoder,Date:Clock,Map,console};
vm.runInNewContext(fs.readFileSync("custom_components/my_portfolio/www/my-portfolio-card.js","utf8"),context);
const Card=registry.get("my-portfolio-card");
const card=new Card();card.setConfig({language:"sv"});
const row={name:"<script>unsafe</script>",symbol:"BTC",kind:"crypto",instrument_id:"crypto:bitcoin",quantity:"0.001",values:{SEK:"100",USD:"10"},prices:{SEK:"100000",USD:"10000"},allocation:{SEK:"100",USD:"100"},analysis:{signal:"BUY",market_score:80,risk_score:20},quote_status:"observed",quote_source:"coingecko"};
const data={totals:{SEK:{complete:true,value:"100",cash:"0",priced_count:1,holding_count:1},USD:{complete:true,value:"10",cash:"0",priced_count:1,holding_count:1}},holdings:[row],status:{revx_enabled:true,manual_balance_available:false},balances_available:true,balances_stale:false,inbox:{unique_transactions:1},journal_event_count:0};
let calls=[];
card._hass={user:{is_admin:true},callApi:async(method,path,body)=>{calls.push([method,path,body]);return path.includes("view=dashboard")?data:{points:[{t:"2026-01-01T00:00:00Z",v:"100"},{t:"2026-01-01T00:15:00Z",v:"101"}]};}};
(async()=>{
 const csvCard=new Card();csvCard.setConfig({language:"sv"});csvCard._csvOpen=true;
 csvCard._csvPreview={read_only:true,rows:[{at:"2026-01-01T00:00:00Z",symbol:"SOL",type:"Buy - Revolut X",quantity:"1",value:{amount:"48",currency:"USD"},fee:{amount:"0.05",currency:"USD"}}]};
 assert.match(csvCard._csvPanel(),/Totalt debiterat USD/);
 csvCard._revxCsvTotal="48.05";csvCard._revxCsvPlan={funding:"800",converted_sek:"740",converted_usd:"70",charged_usd:"48.05",quantity:"1",symbol:"SOL",approx_sek_cost:"508",new_count:3,duplicate_count:0};
 assert.match(csvCard._csvPanel(),/Bokför granskad import/);
 const summaryCard=new Card();summaryCard.setConfig({language:"sv"});
 const grouped=[
   {origin:"revstock",account:"Revolut aktier",kind:"equity",values:{SEK:"100",USD:"10"},cost_basis:{currencies:{SEK:{invested:"80"},USD:{invested:"8"}}}},
   {origin:"revx",account:"Revolut X",kind:"crypto",values:{SEK:"200",USD:"20"},cost_basis:{currencies:{SEK:{invested:"220"},USD:{invested:"22"}}}},
   {origin:"revx",account:"Revolut X",kind:"cash",available:"2",prices:{SEK:"10",USD:"1"},values:{SEK:"20",USD:"2"}},
   {origin:"nordnet",account:"Nordnet ISK",kind:"equity",values:{SEK:"300",USD:"30"},cost_basis:{currencies:{SEK:{invested:"250"},USD:{invested:"25"}}}},
   {origin:"nordnet",account:"Nordnet ISK",kind:"cash",available:"50",prices:{SEK:"1",USD:"0.1"},values:{SEK:"50",USD:"5"}}
 ];
 const summary=()=>summaryCard._brokerSummary(grouped,{balances_available:true,balances_stale:false});
 let g=summary();assert.match(g,/<b>Revolut<\/b>/);assert.match(g,/<b>Nordnet<\/b>/);assert.match(g,/<span>Fonder<\/span><b>0,00/);
 assert.match(g,/<span>Kontanter · Revolut X<\/span><b>20,00/);assert.match(g,/<span>Kontanter · Nordnet ISK<\/span><b>50,00/);
 assert.match(g,/<span>Summa inkl. tillgängliga kontanter<\/span><b>320,00/);assert.match(g,/<span>Summa inkl. tillgängliga kontanter<\/span><b>350,00/);
 assert.match(g,/<span>Aktier<\/span><b>100,00[^<]*<\/b><small class="gain">\+ 20,00/);
 assert.match(g,/<span>Krypto<\/span><b>200,00[^<]*<\/b><small class="loss">−20,00/);
 grouped[1].values.SEK=null;grouped[1].fallback={SEK:{value:"190"}};g=summary();assert.match(g,/<span>Krypto<\/span><b>≈ 190,00/);
 grouped[1].fallback={};g=summary();assert.match(g,/<span>Krypto<\/span><b>—/);
 summaryCard._currency="USD";g=summary();assert.match(g,/<span>Kontanter · Revolut X<\/span><b>2,00/);
 g=summaryCard._brokerSummary(grouped,{balances_available:true,balances_stale:true});assert.match(g,/<span>Krypto<\/span><b>—/);assert.match(g,/<span>Kontanter · Revolut X<\/span><b>—/);
 summaryCard._currency="SEK";grouped.push({origin:"nordnet",account:"Nordnet ISK 2",kind:"equity",values:{SEK:"40"},cost_basis:{currencies:{SEK:{invested:"35"}}}});
 g=summary();assert.match(g,/<span>↳ Nordnet ISK<\/span><b>300,00/);assert.match(g,/<span>↳ Nordnet ISK 2<\/span><b>40,00/);
 const alt=new Card();alt.setConfig({language:"sv"});
 const key="revx:BTC", when="2026-01-01T00:00:00Z";
 const holding={...row,key,values:{SEK:null},prices:{SEK:null},allocation:{SEK:null},quote_status:"missing",
   rule:{},fallback:{SEK:{kind:"last",value:"101",unit_price:"101000",price:"101000",currency:"SEK",at:when,source:"<bad>"}}};
 const model={...data,holdings:[holding],totals:{SEK:{complete:false,holding_count:1,priced_count:0,fallback_count:1,estimated_value:"101"}},
   performance_summary:{SEK:{estimated_result:"1",estimated_pct:"1",estimated_unrealized:"1",holdings_unrealized:"1",holdings_unrealized_pct:"1"}}};
 let saved=null;
 alt._hass={user:{is_admin:true},callApi:async(method,url,body)=>{
   if(method==="POST"){saved=body;return {saved:true};}
   return url.includes("view=dashboard")?model:{group:"holdings",points:[],series:{estimated:[{t:when,v:"101"}],partial:[]}};
 }};
 await alt._load();await alt._loadHistory();
 alt._click({target:{closest:()=>({dataset:{act:"portfoliohistory"}})}});
 const clickPrice=act=>alt._click({target:{closest:()=>({dataset:{act,value:key}})}});
 clickPrice("coverage");clickPrice("holding");clickPrice("priceedit");
 assert.match(alt.shadowRoot.innerHTML,/Uppskattat portföljvärde/);
 assert.match(alt.shadowRoot.innerHTML,/Orealiserad avkastning/);
 assert.match(alt.shadowRoot.innerHTML,/Senast känd/);
 assert.match(alt.shadowRoot.innerHTML,/Uppskattade/);
 assert.doesNotMatch(alt.shadowRoot.innerHTML,/<bad>/);
 assert.match(alt.shadowRoot.innerHTML,/data-act="pricesave"/);
 alt._priceInput({dataset:{key,price:"price"},value:"0,021"});
 alt._priceInput({dataset:{key,price:"sensor"},value:"sensor.btc"});
 await alt._savePrice(key);
 assert.equal(saved.action,"set_price_rule");
 assert.equal(saved.data.price,"0.021");
 assert.equal(saved.data.sensor,"sensor.btc");
 assert.equal(saved.data.key,key);
 await card._load();
 assert.match(card.shadowRoot.innerHTML,/data-act="portfoliohistory" aria-expanded="false"/);
 card._click({target:{closest:()=>({dataset:{act:"portfoliohistory"}})}});
 assert.match(card.shadowRoot.innerHTML,/data-act="portfoliohistory" aria-expanded="true"/);
 card._render();assert.match(card.shadowRoot.innerHTML,/data-act="portfoliohistory" aria-expanded="true"/);
 assert.match(card.shadowRoot.innerHTML,/100,00/);
 assert.match(card.shadowRoot.innerHTML,/Innehavens utveckling/);
 assert.equal(card._historyGroup,"holdings");
 assert(calls.some(x=>x[1].includes("group=holdings")));
 assert.match(card.shadowRoot.innerHTML,/&lt;script&gt;unsafe&lt;\/script&gt;/);
 assert.doesNotMatch(card.shadowRoot.innerHTML,/<script>unsafe/);
 assert.match(card.shadowRoot.innerHTML,/BUY/);
 assert.match(card.shadowRoot.innerHTML,/data-act="manual" disabled/);
 card._currency="USD";card._render();assert.match(card.shadowRoot.innerHTML,/10,00/);
 card._expanded="BTC";await card._loadAsset();assert.match(card.shadowRoot.innerHTML,/Kursutveckling/);
 assert(calls.some(x=>x[1].includes("market_insights/local_history")));
 row.quote_session="closed";row.quote_at="2026-01-01T00:00:00Z";
 row.fx={SEK:{base:"USD",target:"SEK",rate:"10",observed_at:"2026-01-02T00:00:00Z",session:"open"}};
 card._currency="SEK";card._render();
 assert.match(card.shadowRoot.innerHTML,/Stängd marknad/);
 assert.match(card.shadowRoot.innerHTML,/Valutakurs/);
 card._currency="USD";

 // US trading sessions compress known market closures but preserve breaks.
 const stock={...row,name:"Example",symbol:"TEST",kind:"equity",instrument_id:"equity:XNAS:TEST",quantity:"1",values:{SEK:"100",USD:"10"},prices:{SEK:"100",USD:"10"}};
 card._data.holdings.push(stock);card._expanded="TEST";card._currency="SEK";card._assetPeriod="7D";
 const k=stock.instrument_id+":SEK:7D";
 card._assetCharts.set(k,{points:[{t:"2026-12-21T20:45:00Z",v:"100"},{t:"2026-12-21T21:00:00Z",v:"101"},{t:"2026-12-22T14:30:00Z",v:"102"},{t:"2026-12-22T17:00:00Z",v:"103"}]});
 card._render();
 assert.match(card.shadowRoot.innerHTML,/Handelstid · planerad referenskalender/);
 assert.match(card.shadowRoot.innerHTML,/Komprimerad handelspaus/);
 assert.match(card.shadowRoot.innerHTML,/class="chart-axis"/);
 assert.equal((card._row(stock,1).match(/<circle cx=/g)||[]).length,5);
 assert.equal((card._row(stock,1).match(/stroke-width="2" vector-effect/g)||[]).length,1);
 const outside={...stock,instrument_id:"equity:UNKNOWN:TEST"};card._data.holdings[1]=outside;
 card._assetCharts.set(outside.instrument_id+":SEK:7D",card._assetCharts.get(k));card._render();
 assert.doesNotMatch(card.shadowRoot.innerHTML,/Handelstid · planerad referenskalender/);
 card._data.holdings.pop();card._expanded="BTC";card._currency="USD";
 // Yahoo export appears for a loaded dashboard and cannot download an unreviewed preview.
 card._importsOpen=true;card._importTab="yahoo";card._yahooOpen=true;
 card._render();assert.match(card.shadowRoot.innerHTML,/Yahoo-export · förhandsversion/);
 assert.match(card.shadowRoot.innerHTML,/class="import-header"[^]*?data-act="imports"[^]*?class="import-tabs"/);
 card._yahooOpen=true;card._yahooPreview={items:[],complete:false,broker_reconciled:false,csv:null,event_count:0};card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="yahoodownload" disabled/);
 assert.match(card.shadowRoot.innerHTML,/Export spärrad/);
 card._yahooPreview={items:[],complete:true,broker_reconciled:true,csv:"test",event_count:0};card._yahooReviewed=false;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="yahoodownload" disabled/);
 await card._change({target:{dataset:{yahoo:"review"},checked:true}});
 assert.doesNotMatch(card.shadowRoot.innerHTML,/data-act="yahoodownload" disabled/);
 card._yahooDirty=true;card._render();assert.match(card.shadowRoot.innerHTML,/data-act="yahoodownload" disabled/);
 // Verify chart changes, historical crossing, review guard and price display.
 row.cost_basis={currencies:{USD:{average:"100.5",invested:"0.1005",unrealized:"0.1",unrealized_pct:"10"}},timeline:[{at:"2025-12-31T23:59:00Z",kind:"buy",average:{USD:"100.5"}}]};
 card._render();
 assert.match(card.shadowRoot.innerHTML,/Kursförändring/);
 assert.match(card.shadowRoot.innerHTML,/Ofullständig periodhistorik/);
 assert.match(card.shadowRoot.innerHTML,/stroke="#f06674"/);
 assert.match(card.shadowRoot.innerHTML,/stroke="#48dfa0"/);
 assert.match(card.shadowRoot.innerHTML,/Genomsnittligt anskaffningspris/);
 assert.match(card.shadowRoot.innerHTML,/Orealiserat/);
 // One price segment can cross both thresholds in either direction.
 const chartKey=row.instrument_id+":USD:7D";
 const previousPlot=card._assetCharts.get(chartKey);
 const chartPoints=(a,b)=>[{t:"2026-01-01T00:00:00Z",v:a},{t:"2026-01-01T00:15:00Z",v:b}];
 const basisClick=value=>card._click({target:{closest:()=>({dataset:{act:"basis",key:"BTC",value}})}});
 const html=()=>card._row(row,0);
 const strokes=()=>Array.from(html().matchAll(/stroke="(#[0-9a-f]{6})" stroke-width="2"/g),x=>x[1]);
 const before=row.cost_basis;
 const setRefs=(incl,excl,at="2025-12-31T23:59:00Z")=>{
   row.cost_basis={currencies:{USD:{average:incl,average_ex_fees:excl}},
     timeline:[{at,kind:"buy",average:{USD:incl},average_ex_fees:{USD:excl}}]};
 };
 setRefs(104,102);
 card._assetCharts.set(chartKey,{points:chartPoints(100,106)});
 assert.deepEqual(strokes(),["#f06674","#ffad42","#48dfa0"]);
 assert.match(html(),/data-basis="incl"/);assert.match(html(),/data-basis="excl"/);
 card._assetCharts.set(chartKey,{points:chartPoints(106,100)});
 assert.deepEqual(strokes(),["#48dfa0","#ffad42","#f06674"]);
 setRefs(104,102,"2026-01-01T00:05:00Z");
 assert.equal(strokes()[0],"#a2afbf");
 setRefs(180,102);
 const axis=()=>html().match(/class="chart-axis"[^>]*>(.*?)<\/div>/)[1];
 const fullAxis=axis();
 basisClick("incl");
 assert.doesNotMatch(html(),/data-basis="incl"/);assert.match(html(),/data-basis="excl"/);
 assert.notEqual(axis(),fullAxis);
 basisClick("excl");assert.doesNotMatch(html(),/data-basis=/);
 assert.deepEqual(strokes(),["#ffad42","#f06674"]);
 basisClick("incl");basisClick("excl");
 setRefs(103,103);assert.deepEqual(strokes(),["#48dfa0","#f06674"]);
 row.cost_basis=before;card._assetCharts.set(chartKey,previousPlot);
 card._currency="SEK";
 assert.match(card._money(1486.925932,"equity"),/1[\s\u00a0]486,93/);
 card._currency="USD";
 card._data.performance_summary={USD:{holdings_cost:"100",holdings_unrealized:"12",holdings_unrealized_pct:"12",scope_complete:true,market_fx:true,basis_count:1,security_count:1,net_flow_count:1,flow_count:1,cash_flow_complete:true}};
 card._data.totals.USD.holdings_value="112";
 card._history={group:"holdings",currency:"USD",period:card._period,points:[],series:{estimated:[{t:"2026-01-01T10:00:00Z",v:"110",basis:"100"},{t:"2026-01-01T10:15:00Z",v:"112",basis:"100"}]}};
 card._data.missing_external_flows=[{key:"fake",at:"2026-01-01T00:00:00Z",amount:"100",kind:"deposit"}];
 card._importsOpen=true;card._importTab="flows";card._flowOpen=true;card._showPortfolioHistory=true;card._render();
 assert.match(card.shadowRoot.innerHTML,/Orealiserad avkastning/);
 assert.match(card.shadowRoot.innerHTML,/data-portfolio-basis="true"/);
 const portfolioHistory=card._history;
 card._history={...portfolioHistory,series:{estimated:[{t:"2026-01-01T10:00:00Z",v:"110",basis:"100"},{t:"2026-01-01T10:15:00Z",v:"112",basis:null}]}};
 card._render();assert.doesNotMatch(card.shadowRoot.innerHTML,/data-portfolio-basis="true"/);
 card._history=portfolioHistory;card._render();
 assert.match(card.shadowRoot.innerHTML,/class="gain">[^<]+\(\+12 %\)/);
 assert.match(card.shadowRoot.innerHTML,/Historisk referenskurs/);
 assert.match(card.shadowRoot.innerHTML,/data-act="flowconfirm"[^>]+disabled/);
 await card._confirmFlow("fake");assert(!calls.some(x=>x[2]?.action==="confirm_external_flow"));
 const nn=new Card();nn.setConfig({language:"sv"});nn._csvOpen=true;nn._render=()=>{};
 const bytes=Buffer.from("\ufeffId\tBokföringsdag\tAffärsdag","utf16le");
 await nn._change({target:{dataset:{csv:"files"},files:[{name:"demo.csv",size:bytes.length,arrayBuffer:async()=>bytes}]}});
 assert(nn._isNordnet());
 nn._hass={callApi:async(method,path,body)=>{
   assert.equal(body.action,"nordnet_csv_preview");
   return {nordnet:true,choices:{},rows:[{kind:"buy",ticker:"<unsafe>",date:"2025-01-03",amount:"-203.01",fee:"3",balance:"46.99"}],flow_matches:[]};
 }};
 await nn._reviewCsv(false);
 assert.match(nn._csvPanel(),/46.99 SEK/);assert.doesNotMatch(nn._csvPanel(),/<unsafe>/);
 card._importTab="csv";card._csvOpen=true;
 await card._change({target:{dataset:{csv:"files"},files:[{name:"one.csv",size:5,text:async()=>"first"}]}});
 await card._change({target:{dataset:{csv:"files"},files:[{name:"two.csv",size:6,text:async()=>"second"},{name:"copy.csv",size:5,text:async()=>"first"}]}});
 assert.equal(card._csvFiles.length,2);assert.equal(card._csvNames[1],"two.csv");
 card._click({target:{closest:()=>({dataset:{act:"csvremove",value:"0"}})}});assert.equal(card._csvFiles.length,1);
 card._csvFiles=["fake"];card._csvNames=["statement.csv"];card._csvPreview={preview_token:"opaque",new_count:0,matched_count:3,account:"Demo",rows:[],flow_matches:[]};
 card._csvReviewed=false;card._showTransactions=true;card._txPage={offset:0,count:1,rows:[{at:"2026-01-01T00:00:00Z",kind:"buy",postings:[{account:"Demo",asset:"USD",amount:"-5",role:"principal"}]}]};
 card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="csvcommit" disabled/);
 assert.match(card.shadowRoot.innerHTML,/Köp · Demo/);
 assert.match(card.shadowRoot.innerHTML,/data-act="txfilter" data-value="equity"/);
 card._data.missing_reference_times=["2026-01-01T00:00:00+00:00"];card._importTab="references";card._referenceOpen=true;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="referenceconfirm"[^>]+disabled/);
 await card._confirmReference(card._data.missing_reference_times[0]);assert(!calls.some(x=>x[2]?.action==="confirm_historical_reference"));
 await card._reviewCsv(true);assert(!calls.some(x=>x[2]?.action==="revolut_csv_commit"));
 card._importTab="revx";card._revxOpen=true;card._revxPreview={preview_token:"opaque",new_count:2,start_ms:0,end_ms:1,purchases:[]};
 card._revxReviewed=false;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="revxcommit" disabled/);
 await card._reviewRevx(true);assert(!calls.some(x=>x[2]?.action==="revx_import_commit"));
 await card._manual();assert(!calls.some(x=>x[0]==="POST"));
 card._data.totals.USD={complete:false,value:null,priced_subtotal:null,priced_count:0,holding_count:1};card._render();
 assert.match(card.shadowRoot.innerHTML,/Värderat delbelopp/);
 card._importsOpen=true;card._render();assert.doesNotMatch(card.shadowRoot.innerHTML,/Portfolio Performance · Import/);
 // Reviewed Easy Stock daily history is shown in its own currency, with date-only labels.
 const dailyCard=new Card();dailyCard.setConfig({language:"sv"});dailyCard._currency="SEK";dailyCard._assetPeriod="7D";
 const dailyRow={...row,name:"Demo",symbol:"DEMO",kind:"equity",key:"demo",instrument_id:"equity:XNYS:DEMO",
   values:{SEK:null,USD:null},prices:{SEK:null,USD:null},allocation:{SEK:null,USD:null},quote_status:"missing",rule:{},
   fallback:{SEK:{kind:"sensor",value:"20",unit_price:"20",price:"2",currency:"USD",at:when,source:"sensor.demo",unrealized:"-1"}},
   cost_basis:{currencies:{SEK:{average:"21",invested:"21",unrealized:null,market_fx:true}},timeline:[]}};
 dailyCard._data={...data,holdings:[dailyRow]};dailyCard._expanded="demo";
 let dailyCalls=[];dailyCard._hass={callApi:async(method,url)=>{
   dailyCalls.push(url);
   if(url.includes("local_history"))return {points:[]};
   return {instrument_id:dailyRow.instrument_id,status:"available",history:{status:"available",source:"easy_stock_local_cache",identity_status:"user_confirmed_unverified",timeframe:"1d",timestamp_kind:"exchange_date",currency:"USD",adjustment_status:"unknown",points:[{date:"2025-12-30",close:"1.9"},{date:"2025-12-31",close:"2.0"},{date:"2026-01-01",close:"2.1"}]}};
 }};
 await dailyCard._loadAsset();const dailyHtml=dailyCard._row(dailyRow,0);
 assert.match(dailyHtml,/dagliga stängningskurser i USD/);
 assert.match(dailyHtml,/US\$/);assert.doesNotMatch(dailyHtml,/≈ ≈/);
 assert.doesNotMatch(dailyHtml,/data-basis="incl"/);
 assert(dailyCalls.some(url=>url.includes("myportfolio_sources")));
 // Daily close and cost basis use the history currency and the exchange date.
 const dailyWithBasis={...dailyRow,cost_basis:{currencies:{...dailyRow.cost_basis.currencies,USD:{average:"2.40",average_ex_fees:null,invested:"2.40"}},timeline:[{at:"2026-01-01T18:00:00Z",kind:"buy",average:{USD:"2.40"},average_ex_fees:{USD:null}}]}};
 const dailyPlot=dailyCard._assetCharts.get(dailyRow.instrument_id+":SEK:7D");
 dailyPlot.timezone="America/New_York";
 const purchaseHtml=dailyCard._row(dailyWithBasis,0);
 assert.match(purchaseHtml,/data-basis="incl"/);assert.doesNotMatch(purchaseHtml,/data-basis="excl"/);
 assert.match(purchaseHtml,/Inkl\. avgifter/);assert.match(purchaseHtml,/2,40\s*US\$/);
 assert.match(purchaseHtml,/Inköp visas per börsdag/);assert.match(purchaseHtml,/>K<\/text>/);
 assert.match(purchaseHtml, /fill="#f06674"/);
 const mapped=dailyCard._dailyTimeline([{at:"2026-01-02T02:00:00Z",kind:"buy"}],"America/New_York");
 assert.equal(mapped[0].at,"2026-01-01T00:00:00Z");
 assert.equal(dailyCard._dailyTimeline([],"not/a-timezone"),null);
 dailyCard._hiddenBasis.set("demo",new Set(["incl"]));
 assert.doesNotMatch(dailyCard._row(dailyWithBasis,0),/data-basis="incl"/);
 dailyCard._hiddenBasis.clear();
 const bothBasis={...dailyWithBasis,cost_basis:{currencies:{USD:{average:"2.40",average_ex_fees:"2.30"}},timeline:[{at:"2025-12-31T18:00:00Z",kind:"buy",average:{USD:"2.40"},average_ex_fees:{USD:"2.30"}}]}};
 assert.match(dailyCard._row(bothBasis,0),/data-basis="excl"/);
 const missingRow={...dailyRow,fallback:{}};
 assert.doesNotMatch(dailyCard._row(missingRow,0),/≈\s*—/);
 const fundingRow={...dailyRow,cost_basis:{currencies:{SEK:{average:"91",invested:"264.84",market_fx:true}},timeline:[{at:"2025-12-31T12:00:00Z",kind:"buy",fx_reference:{source:"revolut_cash_funding",rate:"10.5935"}}]}};
 const fundingHtml=dailyCard._row(fundingRow,0);
 assert.match(fundingHtml,/Genomsnittlig valutakurs från matchade insättningar/);
 assert.match(fundingHtml,/USD\/SEK 10,5935/);
 const feeCard=new Card();feeCard.setConfig({language:"sv"});
 const feeRow={cost_basis:{timeline:[{at:"2026-01-01T10:00:00Z",trade_fee:{key:"fee-key",currency:"USD",total:"25",amount:null}}]}};
 assert.match(feeCard._tradeFeePanel(feeRow),/Avgifter för Revolut-köp/);
 assert.match(feeCard._tradeFeePanel(feeRow),/data-fee="fee-key"/);
 let savedFee=null;feeCard._hass={callApi:async(method,url,body)=>{savedFee=body;return {saved:true};}};feeCard._load=async()=>{};
 feeCard._feeDrafts.set("fee-key","0,95");await feeCard._saveTradeFee("fee-key");
 assert.equal(savedFee.action,"confirm_trade_fee");assert.equal(savedFee.data.amount,"0.95");assert.equal(savedFee.data.reviewed,true);
 const fundRow={...dailyRow,kind:"fund",symbol:"0P0001M5YO.ST",instrument_id:"fund:IE00BNNLSK63"};
 assert.match(dailyCard._row(fundRow,0),/HA-sensor · kursdatum saknas/);
 const fundPreview=dailyCard._nordnetRows({choices:{IE00BNNLSK63:{kind:"fund",name:"Nordnet Teknologi Index",symbol:"0P0001M5YO.ST",currency:"SEK",options:[]}},rows:[]});
 assert.match(fundPreview,/Fond/);assert.match(fundPreview,/Koppla en matchande HA-sensor/);assert.doesNotMatch(fundPreview,/data-nordnet=/);
 const closeRow={...dailyRow,fallback:{SEK:{kind:"daily_last",value:"20",unit_price:"20",price:"2",currency:"USD",source:"easy_stock",timestamp_kind:"exchange_date",observed_date:"2025-12-30",unrealized:"-1"}}};
 const closeHtml=dailyCard._row(closeRow,0);
 assert.match(closeHtml,/Dagsstängning/);assert.match(closeHtml,/2025-12-30/);
 assert.doesNotMatch(closeHtml,/≈\s*≈/);
 const holidayRow={...closeRow,fallback:{SEK:{...closeRow.fallback.SEK,timezone:"America/New_York",observed_date:"2026-12-24"}}};
 assert.equal(dailyCard._currentClosedDaily(holidayRow,Date.parse("2026-12-27T18:00:00Z")),true);
 assert.equal(dailyCard._currentClosedDaily(holidayRow,Date.parse("2026-12-28T16:00:00Z")),false);
 assert.equal(dailyCard._currentClosedDaily({...holidayRow,instrument_id:"equity:XSTO:DEMO"},Date.parse("2026-12-27T18:00:00Z")),false);
 assert.equal(dailyCard._currentClosedDaily({...holidayRow,fallback:{SEK:{...holidayRow.fallback.SEK,observed_date:"2026-12-23"}}},Date.parse("2026-12-27T18:00:00Z")),false);
 const newYearRow={...holidayRow,fallback:{SEK:{...holidayRow.fallback.SEK,observed_date:"2026-12-31"}}};
 assert.equal(dailyCard._currentClosedDaily(newYearRow,Date.parse("2027-01-02T18:00:00Z")),true);
 assert.equal(dailyCard._currentClosedDaily(newYearRow,Date.parse("2027-01-04T16:00:00Z")),false);
 const originalNow=Clock.now;Clock.now=()=>Date.parse("2026-12-27T18:00:00Z");
 const closedCoverage=dailyCard._coverage([holidayRow],{priced_count:0});
 assert.match(closedCoverage,/Dagsstängning 1/);assert.doesNotMatch(closedCoverage,/Inaktuella|chip warn/);
 Clock.now=originalNow;
 // The daily fallback must never be treated as SEK or as verified data for another instrument.
 dailyCard._assetCharts.clear();dailyCard._hass.callApi=async(method,url)=>url.includes("local_history")?{points:[]}:{instrument_id:"equity:XNYS:OTHER",status:"available",history:{status:"available",currency:"SEK",points:[{date:"2025-12-31",close:"200"}]}};
 await dailyCard._loadAsset();assert.equal(dailyCard._assetCharts.get(dailyRow.instrument_id+":SEK:7D").daily,undefined);
 // New CSV identities are reviewed before registering a separate MarketInsights binding.
 const regCard=new Card();regCard.setConfig({language:"sv"});regCard._csvOpen=true;regCard._csvFiles=["synthetic"];
 regCard._csvPreview={unresolved:["DEMO"],candidates:{DEMO:[]},rows:[],flow_matches:[],account:"Test",new_count:1,matched_count:0};
 regCard._click({target:{closest:()=>({dataset:{act:"instrumentstart",value:"DEMO"}})}});
 assert.match(regCard._csvPanel(),/Börsens MIC/);
 await regCard._change({target:{dataset:{instrument:"mic"},value:"XNAS"}});
 const candidate={entity_id:"sensor.demo",quote_status:"fresh",currency:{observed:"USD",status:"matches"},isin:{status:"unverified"},exchange_mic:{status:"unverified"},instrument_type:{status:"unverified"},timestamp_kind:"ha_state_update_not_trade_time"};
 let regCalls=[],savedItem=null;
 regCard._hass={callApi:async(method,url,body)=>{
   regCalls.push({method,url,body});
   if(url.endsWith("myportfolio_candidates"))return {candidates:[candidate]};
   if(url.endsWith("myportfolio_registry")&&method==="GET")return {revision:4,instruments:[]};
   if(url.endsWith("myportfolio_registry")&&method==="POST"){savedItem=body.instrument;return {revision:5};}
   if(url.includes("myportfolio_sources?")&&method==="GET")return {registry_revision:5,binding_revision:2,status:"unbound"};
   if(url.endsWith("myportfolio_sources")&&method==="POST")return {changed:true,binding_revision:3};
   if(url==="my_portfolio"&&body.action==="revolut_csv_preview")return {unresolved:[],candidates:{DEMO:["equity:XNAS:DEMO"]},selected_mappings:{DEMO:"equity:XNAS:DEMO"},rows:[],flow_matches:[],account:"Test",new_count:1,matched_count:0};
   throw Error("unexpected API");
 }};
 await regCard._searchInstrument();
 assert.equal(regCalls.length,1);assert.deepEqual(Object.keys(regCalls[0].body),["instrument"]);
 assert(!JSON.stringify(regCalls[0].body).includes("synthetic"));
 await regCard._change({target:{dataset:{instrument:"entity"},value:"sensor.demo"}});
 await regCard._saveInstrument();assert.equal(regCalls.length,1); // no review, no mutation
 await regCard._change({target:{dataset:{instrument:"review"},checked:true}});
 await regCard._saveInstrument();
 assert.equal(savedItem.instrument_id,"equity:XNAS:DEMO");
 assert(regCalls.some(x=>x.url.endsWith("myportfolio_sources")&&x.body.reviewed===true));
 assert(regCalls.some(x=>x.body?.action==="revolut_csv_preview"));
 assert(!regCalls.some(x=>x.body?.action==="revolut_csv_commit"));
 assert.equal(regCard._csvReviewed,false);
 const unsafe=new Card();unsafe.setConfig({language:"sv"});unsafe._csvFiles=["synthetic"];
 unsafe._csvPreview={unresolved:["DEMO"],candidates:{DEMO:[]},rows:[],flow_matches:[]};
 unsafe._instrumentDraft={ticker:"DEMO",name:"DEMO",mic:"XNAS",isin:"",candidates:[{...candidate,isin:{status:"conflict"}}],entity:"sensor.demo",reviewed:true};
 unsafe._instrumentDraft.searched=JSON.stringify(unsafe._instrumentMetadata());
 let unsafeCalls=[];unsafe._hass={callApi:async(...a)=>{unsafeCalls.push(a);return {};}};
 await unsafe._saveInstrument();assert.equal(unsafeCalls.length,0);
 // A failed binding leaves the registered identity intact and can be retried safely.
 const retry=new Card();retry.setConfig({language:"sv"});retry._csvFiles=["synthetic"];
 retry._csvPreview={unresolved:["DEMO"],candidates:{DEMO:[]},rows:[],flow_matches:[]};
 retry._instrumentDraft={ticker:"DEMO",name:"DEMO",mic:"XNAS",isin:"",candidates:[candidate],entity:"sensor.demo",reviewed:true};
 retry._instrumentDraft.searched=JSON.stringify(retry._instrumentMetadata());
 let stored=null,bindAttempts=0,registerCount=0;
 retry._hass={callApi:async(method,url,body)=>{
   if(url.endsWith("myportfolio_registry")&&method==="GET")return {revision:stored?1:0,instruments:stored?[stored]:[]};
   if(url.endsWith("myportfolio_registry")&&method==="POST"){registerCount++;stored=body.instrument;return {revision:1};}
   if(url.includes("myportfolio_sources?")&&method==="GET")return {registry_revision:1,binding_revision:0,status:"unbound"};
   if(url.endsWith("myportfolio_sources")&&method==="POST"){if(++bindAttempts===1)throw Error("bind failed");return {changed:true};}
   if(url==="my_portfolio")return {unresolved:[],candidates:{},rows:[],flow_matches:[]};
   throw Error("unexpected API");
 }};
 await retry._saveInstrument();assert.equal(registerCount,1);assert.equal(retry._instrumentDraft.reviewed,false);
 assert.match(retry._instrumentDraft.message,/registrerades/);
 retry._instrumentDraft.reviewed=true;await retry._saveInstrument();
 assert.equal(registerCount,1);assert.equal(bindAttempts,2);assert.equal(retry._instrumentDraft,null);
 // Differing existing metadata is never overwritten by the preview flow.
 const conflict=new Card();conflict.setConfig({language:"sv"});conflict._csvFiles=["synthetic"];
 conflict._csvPreview={unresolved:["DEMO"],candidates:{DEMO:[]},rows:[],flow_matches:[]};
 conflict._instrumentDraft={ticker:"DEMO",name:"DEMO",mic:"XNAS",isin:"",candidates:[candidate],entity:"sensor.demo",reviewed:true};
 conflict._instrumentDraft.searched=JSON.stringify(conflict._instrumentMetadata());
 let writes=0;conflict._hass={callApi:async(method,url)=>{if(method==="POST")writes++;return {revision:1,instruments:[{...conflict._instrumentMetadata(),name:"Different"}]};}};
 await conflict._saveInstrument();assert.equal(writes,0);assert(conflict._instrumentDraft.message);
 // Nordnet starts with the CSV ISIN and needs an explicitly reviewed ticker.
 const nord=new Card();nord.setConfig({language:"sv"});nord._csvFiles=["Id\tBokföringsdag synthetic"];
 nord._csvPreview={nordnet:true,choices:{US0000000001:{name:"Demo",currency:"USD",symbol:null,options:[]}},rows:[],flow_matches:[]};
 nord._click({target:{closest:()=>({dataset:{act:"nordnetinstrument",value:"US0000000001"}})}});
 assert.equal(nord._instrumentDraft.isin,"US0000000001");
 assert.match(nord._instrumentPanel("US0000000001","nordnet"),/readonly/);
 await nord._change({target:{dataset:{instrument:"ticker"},value:"DEMO"}});
 await nord._change({target:{dataset:{instrument:"mic"},value:"XNAS"}});
 assert.equal(nord._instrumentMetadata().isin,"US0000000001");
 let nordCalls=[];nord._hass={callApi:async(method,url,body)=>{
   nordCalls.push({method,url,body});
   if(url.endsWith("myportfolio_candidates"))return {candidates:[candidate]};
   if(url.endsWith("myportfolio_registry")&&method==="GET")return {revision:0,instruments:[]};
   if(url.endsWith("myportfolio_registry")&&method==="POST")return {revision:1};
   if(url.includes("myportfolio_sources?")&&method==="GET")return {registry_revision:1,binding_revision:0,status:"unbound"};
   if(url.endsWith("myportfolio_sources")&&method==="POST")return {changed:true};
   if(url==="my_portfolio"&&body.action==="nordnet_csv_preview")return {nordnet:true,choices:{},rows:[],flow_matches:[]};
   throw Error("unexpected API");
 }};
 await nord._searchInstrument();await nord._change({target:{dataset:{instrument:"entity"},value:"sensor.demo"}});
 await nord._change({target:{dataset:{instrument:"review"},checked:true}});await nord._saveInstrument();
 assert.equal(nordCalls.find(x=>x.url.endsWith("myportfolio_registry")&&x.method==="POST").body.instrument.isin,"US0000000001");
 assert.equal(nordCalls.find(x=>x.body?.action==="nordnet_csv_preview").body.data.mappings.US0000000001,"equity:XNAS:DEMO");
 assert(!nordCalls.some(x=>x.body?.action==="nordnet_csv_commit"));
 // Legacy comparison displays candidates without exposing a booking action.
 const audit=new Card();audit.setConfig({language:"sv"});audit._csvFiles=["synthetic"];
 audit._hass={callApi:async(method,url,body)=>{assert.equal(body.action,"legacy_compare");return {read_only:true,can_replace:false,broker_unmatched:1,counts:{candidate:1},rows:[{account:"Test",at:when,kind:"buy",symbol:"DEMO",amount:"31",currency:"USD",quantity:"2",status:"candidate",broker_at:when,broker_symbol:"DEMO",pp_fee:"1",separate_fee:true,fees_match:null}]};}};
 await audit._compareLegacy();const auditHtml=audit._legacyComparisonPanel();
 assert.match(auditHtml,/Skrivskyddad jämförelse/);assert.match(auditHtml,/Möjlig matchning/);
 assert.match(auditHtml,/Avgift kan inte jämföras/);assert.doesNotMatch(auditHtml,/data-act="csvcommit"/);
 audit._legacyComparison.file_rows=[{at:when,kind:"buy",symbol:"DEMO",amount:"5",currency:"USD",quantity:"1",status:"booked",account:"Demo account",pp_candidate:false}];
 assert.match(audit._legacyComparisonPanel(),/Redan bokförd/);assert.match(audit._legacyComparisonPanel(),/Demo account/);
 audit._legacyComparison.broker="revolut";audit._hass={callApi:async(method,url,body)=>{assert.equal(body.action,"legacy_simulate");return {read_only:true,can_apply:false,simulated:true,account:"Test",balances_unchanged:true,changes:[{kind:"buy",symbol:"DEMO",net_amount:"31",currency:"USD",old_at:when,broker_at:when,fee_from_pp:"1"}],bases:[{symbol:"DEMO",before:{costs:{USD:"31"},excluding_fees:{USD:"15"}},after:{costs:{USD:"31"},excluding_fees:{USD:null}}}],blockers:["fee_excluded_basis_changed","replacement_not_implemented"]};}};
 await audit._simulateLegacy();let simHtml=audit._legacySimulationPanel();
 assert.match(simHtml,/Simulerad ersättning/);assert.match(simHtml,/Inget bokförs eller ersätts/);
 assert.match(simHtml,/exklusive avgifter ändras eller saknas/);assert.doesNotMatch(simHtml,/data-act="csvcommit"/);
 audit._resetCsv();assert.equal(audit._legacyComparison,null);assert.equal(audit._legacySimulation,null);
 // Cash is separate from securities, while valuation and allocation still include it.
 const split=new Card();split.setConfig({language:"sv"});
 const stockNok={...row,key:"nokia",name:"Nokia",symbol:"NOK",kind:"equity",instrument_id:"equity:XNYS:NOK",values:{SEK:"100",USD:"10"},prices:{SEK:"100",USD:"10"},allocation:{SEK:"50",USD:"50"},quantity:"1"};
 const cashSek={key:"acct:SEK",name:"SEK",symbol:"SEK",kind:"cash",quantity:"50",account:"Nordnet",values:{SEK:"50",USD:"5"},prices:{SEK:"1",USD:"0.1"},allocation:{SEK:"25",USD:"25"}};
 const cashUsd={...cashSek,key:"acct:USD",name:"USD",symbol:"USD",quantity:"5",account:"Revolut",values:{SEK:"50",USD:"5"},prices:{SEK:"10",USD:"1"}};
 split._data={...data,holdings:[stockNok,cashSek,cashUsd],totals:{SEK:{complete:true,value:"200",cash:"100",priced_count:3,holding_count:3},USD:{complete:true,value:"20",cash:"10",priced_count:3,holding_count:3}}};
 split._render();let htmlSplit=split.shadowRoot.innerHTML;
 assert.match(htmlSplit,/Innehav · 1/);assert.match(htmlSplit,/Kontanter · 2/);assert.match(htmlSplit,/Nokia/);
 assert.doesNotMatch(htmlSplit,/Nordnet<\/span><\/small><small>50 SEK/);assert.match(htmlSplit,/200,00/);
 assert.match(htmlSplit,/title="SEK"/);assert.match(htmlSplit,/title="USD"/);
 split._click({target:{closest:()=>({dataset:{act:"cashsection"}})}});htmlSplit=split.shadowRoot.innerHTML;
 assert.match(htmlSplit,/Nordnet<\/span><\/small><small>50 SEK/);assert.match(htmlSplit,/Revolut<\/span><\/small><small>5 USD/);
 assert.match(htmlSplit,/Växelkurs/);assert.match(htmlSplit,/Innehav · 1/);
 split._filter="crypto";split._render();assert.match(split.shadowRoot.innerHTML,/Innehav · 0/);assert.match(split.shadowRoot.innerHTML,/Kontanter · 2/);
 const nordFund={...stockNok,key:"fund",name:"Nordnet Teknologi Index",symbol:"0P0001M5YO.ST",kind:"fund",instrument_id:"fund:IE00BNNLSK63"};
 split._data.holdings=[stockNok,nordFund,cashSek,cashUsd];split._filter="fund";split._render();
 assert.match(split.shadowRoot.innerHTML,/Innehav · 1/);assert.match(split.shadowRoot.innerHTML,/<b>Nordnet Teknologi Index<\/b>/);
 assert.doesNotMatch(split.shadowRoot.innerHTML,/<b>Nokia<\/b>/);
 const missingCash={...cashUsd,values:{SEK:null,USD:"5"},prices:{SEK:null,USD:"1"}};
 assert.match(split._cashRow(missingCash),/Valutakurs saknas/);
 split._data.holdings=[cashSek,cashUsd];split._filter="all";split._currency="USD";split._render();
 assert.match(split.shadowRoot.innerHTML,/Innehav · 0/);assert.match(split.shadowRoot.innerHTML,/Kontanter · 2/);
 assert.match(split.shadowRoot.innerHTML,/Nordnet<\/span><\/small><small>50 SEK/);
 // Account filters do not merge holdings or change the full-portfolio summary.
 const byAccount=new Card();byAccount.setConfig({language:"sv"});
 const accountStock={...stockNok,name:"Shared equity",symbol:"TST",quantity:"1",kind:"equity",instrument_id:"equity:XNAS:TST",allocation:{SEK:"25",USD:"25"}};
 const aNord={...accountStock,key:"n:1",origin:"nordnet",account:"Nordnet · …1234"};
 const aRev={...accountStock,key:"r:1",origin:"revstock",account:"Revolut aktier"};
 const aLegacy={...accountStock,key:"p:1",origin:"pp",account:"Old broker label"};
 const aCrypto={...row,key:"x:btc",name:"Crypto demo",origin:"revx",account:"Revolut X",allocation:{SEK:"25",USD:"25"}};
 byAccount._data={...data,holdings:[aNord,aRev,aLegacy,aCrypto],totals:{SEK:{complete:true,value:"400",cash:"0",priced_count:4,holding_count:4},USD:{complete:true,value:"40",cash:"0",priced_count:4,holding_count:4}}};
 byAccount._render();let accHtml=byAccount.shadowRoot.innerHTML;
 assert.match(accHtml,/Innehav · 4/);assert.match(accHtml,/nordnet.webp/);assert.match(accHtml,/revolut.svg/);
 assert.equal((accHtml.match(/<b>Shared equity<\/b>/g)||[]).length,3);assert.match(accHtml,/Old broker label/);
 assert.equal(byAccount._accountGroup(aLegacy),"legacy");
 const confirmed={...aLegacy,broker:"revolut",account:"Legacy account"};
 assert.equal(byAccount._accountGroup(confirmed),"revolut");
 assert.match(byAccount._accountBadge(confirmed),/revolut.svg/);
 assert.match(byAccount._accountBadge(confirmed),/kontots ursprung PP/);
 assert.equal(byAccount._accountGroup({...aLegacy,account:"Revolut USD"}),"legacy");
 byAccount._click({target:{closest:()=>({dataset:{act:"accountfilter",value:"nordnet"}})}});accHtml=byAccount.shadowRoot.innerHTML;
 assert.match(accHtml,/Innehav · 1/);assert.match(accHtml,/<span>Nordnet · …1234<\/span>/);assert.doesNotMatch(accHtml,/<span>Old broker label<\/span>/);
 assert.match(accHtml,/Sammanfattningen visar hela portföljen/);assert.match(accHtml,/400,00/);
 byAccount._click({target:{closest:()=>({dataset:{act:"accountfilter",value:"legacy"}})}});accHtml=byAccount.shadowRoot.innerHTML;
 assert.match(accHtml,/<span>Old broker label<\/span>/);assert.doesNotMatch(accHtml,/<span>Nordnet · …1234<\/span>/);
 assert.doesNotMatch(byAccount._accountBadge(aLegacy),/revolut.svg|nordnet.webp/);
 const dangerous={...aNord,account:"<script>bad</script>"};assert.doesNotMatch(byAccount._accountBadge(dangerous),/<script>/);
 // A broker FX write failure retains the files for a safe reviewed retry.
 const fxRetry=new Card();fxRetry.setConfig({language:"sv"});fxRetry._render=()=>{};fxRetry._load=async()=>{};
 fxRetry._csvFiles=["Id\tBokföringsdag synthetic"];fxRetry._csvNames=["statement.csv"];
 fxRetry._csvPreview={preview_token:"reviewed",unresolved:[]};fxRetry._csvReviewed=true;
 fxRetry._hass={callApi:async(method,url,body)=>{assert.equal(body.action,"nordnet_csv_commit");return {new_count:2,matched_count:0,fx_status:"retry_required"};}};
 await fxRetry._reviewCsv(true);assert.equal(fxRetry._csvFiles.length,1);
 assert.match(fxRetry._csvMessage,/Kursunderlag kunde inte sparas/);assert.equal(fxRetry._csvPreview,null);
 console.log("Frontend regression: currency, escaped content, chart, expansion, cooldown, missing valuation OK");
})().catch(e=>{console.error(e);process.exitCode=1;});
