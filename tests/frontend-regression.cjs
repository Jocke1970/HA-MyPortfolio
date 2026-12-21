const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const registry=new Map();
class Element {
  constructor(){this.isConnected=true;}
  attachShadow(){this.shadowRoot={innerHTML:"",addEventListener(){}};}
}
class Clock extends Date { static now(){return Date.parse("2026-01-02T00:00:00Z");} }
const context={HTMLElement:Element,customElements:{get:k=>registry.get(k),define:(k,v)=>registry.set(k,v)},window:{},setInterval:()=>1,clearInterval(){},Intl,TextEncoder,Date:Clock,Map,console};
vm.runInNewContext(fs.readFileSync("custom_components/my_portfolio/www/my-portfolio-card.js","utf8"),context);
const Card=registry.get("my-portfolio-card");
const card=new Card();card.setConfig({language:"sv"});
const row={name:"<script>unsafe</script>",symbol:"BTC",kind:"crypto",instrument_id:"crypto:bitcoin",quantity:"0.001",values:{SEK:"100",USD:"10"},prices:{SEK:"100000",USD:"10000"},allocation:{SEK:"100",USD:"100"},analysis:{signal:"BUY",market_score:80,risk_score:20},quote_status:"observed",quote_source:"coingecko"};
const data={totals:{SEK:{complete:true,value:"100",cash:"0",priced_count:1,holding_count:1},USD:{complete:true,value:"10",cash:"0",priced_count:1,holding_count:1}},holdings:[row],status:{revx_enabled:true,manual_balance_available:false},balances_available:true,balances_stale:false,inbox:{unique_transactions:1},journal_event_count:0};
let calls=[];
card._hass={user:{is_admin:true},callApi:async(method,path,body)=>{calls.push([method,path,body]);return path.includes("view=dashboard")?data:{points:[{t:"2026-01-01T00:00:00Z",v:"100"},{t:"2026-01-01T00:15:00Z",v:"101"}]};}};
(async()=>{
 await card._load();
 assert.match(card.shadowRoot.innerHTML,/100,00/);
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

 // Verify chart changes, historical crossing, review guard and price display.
 row.cost_basis={currencies:{USD:{average:"100.5",invested:"0.1005",unrealized:"0.1",unrealized_pct:"10"}},timeline:[{at:"2025-12-31T23:59:00Z",kind:"buy",average:{USD:"100.5"}}]};
 card._render();
 assert.match(card.shadowRoot.innerHTML,/Kursförändring/);
 assert.match(card.shadowRoot.innerHTML,/Ofullständig periodhistorik/);
 assert.match(card.shadowRoot.innerHTML,/stroke="#f06674"/);
 assert.match(card.shadowRoot.innerHTML,/stroke="#48dfa0"/);
 assert.match(card.shadowRoot.innerHTML,/Genomsnittligt anskaffningspris/);
 assert.match(card.shadowRoot.innerHTML,/Orealiserat/);
 card._currency="SEK";
 assert.match(card._money(1486.925932,"equity"),/1[\s\u00a0]486,93/);
 card._currency="USD";
 card._data.performance_summary={USD:{net_invested:"100",unrealized_holdings:"10",total_result:"12",total_result_pct:"12",net_market_fx:true,unrealized_market_fx:false,market_fx:true,basis_count:1,security_count:1,net_flow_count:1,flow_count:1,cash_flow_complete:true}};
 card._data.missing_external_flows=[{key:"fake",at:"2026-01-01T00:00:00Z",amount:"100",kind:"deposit"}];
 card._importsOpen=true;card._flowOpen=true;card._render();
 assert.match(card.shadowRoot.innerHTML,/Totalt resultat/);
 assert.match(card.shadowRoot.innerHTML,/class="gain">[^<]+\(\+12 %\)/);
 assert.match(card.shadowRoot.innerHTML,/Historisk marknads-FX/);
 assert.match(card.shadowRoot.innerHTML,/data-act="flowconfirm"[^>]+disabled/);
 await card._confirmFlow("fake");assert(!calls.some(x=>x[2]?.action==="confirm_external_flow"));
 card._csvOpen=true;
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
 card._data.missing_reference_times=["2026-01-01T00:00:00+00:00"];card._referenceOpen=true;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="referenceconfirm"[^>]+disabled/);
 await card._confirmReference(card._data.missing_reference_times[0]);assert(!calls.some(x=>x[2]?.action==="confirm_historical_reference"));
 await card._reviewCsv(true);assert(!calls.some(x=>x[2]?.action==="revolut_csv_commit"));
 card._revxOpen=true;card._revxPreview={preview_token:"opaque",new_count:2,start_ms:0,end_ms:1,purchases:[]};
 card._revxReviewed=false;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="revxcommit" disabled/);
 await card._reviewRevx(true);assert(!calls.some(x=>x[2]?.action==="revx_import_commit"));
 await card._manual();assert(!calls.some(x=>x[0]==="POST"));
 card._data.totals.USD={complete:false,value:null,priced_subtotal:null,priced_count:0,holding_count:1};card._render();
 assert.match(card.shadowRoot.innerHTML,/Värderat delbelopp/);
 card._ppOpen=true;card._ppXml="<client/>";card._ppFilename="test.xml";
 card._ppPreview={preview_token:"opaque",new_count:1,duplicate_count:0,skipped_accounts:1,accounts:[{}],securities:[],events:[]};
 card._ppReviewed=false;card._render();
 assert.match(card.shadowRoot.innerHTML,/data-act="ppcommit" disabled/);
 await card._previewPP(true);assert(!calls.some(x=>x[0]==="POST"));
 card._ppReviewed=true;card._hass.callApi=async(method,path,body)=>{calls.push([method,path,body]);return method==="POST"?{new_count:1,duplicate_count:0}:data;};
 await card._previewPP(true);
 assert(calls.some(x=>x[2]?.action==="pp_commit"&&x[2].data.preview_token==="opaque"));
 assert.equal(card._ppXml,null);
 console.log("Frontend regression: currency, escaped content, chart, expansion, cooldown, missing valuation OK");
})().catch(e=>{console.error(e);process.exitCode=1;});
