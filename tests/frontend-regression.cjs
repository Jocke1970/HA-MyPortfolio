const fs=require("node:fs"), vm=require("node:vm"), assert=require("node:assert/strict");
const registry=new Map();
class Element {
  constructor(){this.isConnected=true;}
  attachShadow(){this.shadowRoot={innerHTML:"",addEventListener(){}};}
}
const context={HTMLElement:Element,customElements:{get:k=>registry.get(k),define:(k,v)=>registry.set(k,v)},window:{},setInterval:()=>1,clearInterval(){},Intl,Date,Map,console};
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
