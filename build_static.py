#!/usr/bin/env python3
"""data.json から単一ファイル index.html を生成する。"""
import json, pathlib
base = pathlib.Path(__file__).parent

TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>株スクリーニング・ダッシュボード</title>
<style>
:root{--bg:#0f141b;--card:#18202b;--card2:#1e2836;--tx:#e8eef5;--mut:#93a3b5;--up:#2fbf71;--dn:#e5534b;--acc:#f0b429;--bd:#2a3647}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;font-size:14px;line-height:1.45}
header{position:sticky;top:0;background:rgba(15,20,27,.95);padding:10px 12px;border-bottom:1px solid var(--bd);z-index:5}
h1{font-size:17px;margin:0}h2{font-size:16px;margin:22px 0 8px}h3{font-size:14px;margin:14px 0 6px}
nav{display:flex;gap:6px;overflow-x:auto;margin-top:8px;padding-bottom:2px}nav button{color:var(--tx);background:var(--card2);border:1px solid var(--bd);padding:8px 13px;border-radius:16px;white-space:nowrap;font-size:13.5px;min-height:38px;cursor:pointer}nav button.on{background:var(--acc);color:#141a22;font-weight:700;border-color:var(--acc)}
.tab{display:none}.tab.on{display:block}
.compact .cell{padding:5px 7px}.compact .cell .pr{font-size:14px}.compact svg{height:22px}.compact .cell .nm{font-size:11px}
#tab-dashboard h2{margin:12px 0 5px;font-size:15px}.cal.compact .cell{min-height:48px;padding:4px 7px}.cal.compact .ev{font-size:11px}
.qlist{background:var(--card);border:1px solid var(--bd);border-radius:10px;overflow:hidden}
.qrow{display:grid;grid-template-columns:minmax(0,1fr) 68px 84px;align-items:center;gap:8px;padding:4px 10px;border-bottom:1px solid var(--bd);min-height:38px}
.qrow:last-child{border-bottom:none}
.qname{min-width:0}.qname .nm{font-size:13.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qname .sym{font-size:10.5px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qspark svg{width:68px;height:24px;margin:0}
.qval{text-align:right}.qval .pr{font-size:14.5px;font-weight:700;line-height:1.15}
.qval .ch{display:inline-block;font-size:11px;font-weight:700;color:#fff;border-radius:5px;padding:0 5px;line-height:1.5;min-width:52px;text-align:center}
.qval .ch.up{background:var(--up)}.qval .ch.dn{background:var(--dn)}.qval .ch.flat{background:#5b6b7d}
@media(min-width:700px){.qlist{display:grid;grid-template-columns:1fr 1fr}.qrow:nth-child(odd){border-right:1px solid var(--bd)}}
.toprow{display:flex;justify-content:space-between;gap:8px;align-items:center;background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:5px 9px;margin:4px 0}
main{max-width:1100px;margin:0 auto;padding:0 10px 40px}.mut{color:var(--mut);font-size:12px}.up{color:var(--up)}.dn{color:var(--dn)}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:6px}@media(min-width:700px){.grid{grid-template-columns:repeat(4,1fr)}}
.cell{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:7px 8px;min-width:0}
.cell .nm{font-size:12px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cell .pr{font-size:16px;font-weight:700}.cell .ch{font-size:12px;font-weight:600}
svg{display:block;width:100%;height:34px;margin-top:2px}
.cal{display:grid;grid-template-columns:1fr 1fr;gap:6px}.cal .cell{min-height:74px}
.cal .dt{font-weight:700;font-size:13px}.ev{font-size:11.5px;margin-top:2px}.star{color:var(--acc)}
.card{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:9px 10px;margin:6px 0}
details.card summary{cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:12.5px}th,td{padding:5px 6px;border-bottom:1px solid var(--bd);text-align:right}th:first-child,td:first-child{text-align:left}
.badge{display:inline-block;background:var(--card2);border:1px solid var(--bd);border-radius:10px;padding:1px 7px;font-size:11px;margin:1px 2px 1px 0}
.badge.hot{border-color:var(--acc);color:var(--acc)}.badge.warn{border-color:var(--dn);color:var(--dn)}
.badge.cap{border-color:#b388ff;color:#cdb2ff;font-weight:700}.badge.capwait{border-color:#6cb6ff;color:#6cb6ff}
.capsec{border:1px solid #4a3a6b;border-radius:10px;padding:8px 10px;margin:10px 0;background:#1b1728}.capsec h3{margin:2px 0 6px}
a{color:#6cb6ff}input,select{background:var(--card2);color:var(--tx);border:1px solid var(--bd);border-radius:6px;padding:6px;font-size:13px}
.controls{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.scorebar{height:6px;background:var(--card2);border-radius:3px;overflow:hidden;margin:4px 0}
.scorebar i{display:block;height:100%;background:var(--acc)}
.tk{font-weight:800;font-size:15px}.row{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
</style></head><body>
<header><h1>株スクリーニング・ダッシュボード</h1><div class="mut" id="gen"></div>
<nav id="tabs"><button data-tab="dashboard" class="on">ダッシュボード</button><button data-tab="macro">マクロ</button><button data-tab="sector">セクター</button><button data-tab="cal">予定表</button><button data-tab="screen">スクリーニング</button><button data-tab="bt">フラグ検証</button></nav></header>
<main>
<section id="tab-dashboard" class="tab on">
<h2>マクロ・金利・準備預金</h2><div class="qlist" id="dashMacro"></div>
<h2>セクター</h2><div class="qlist" id="dashSector"></div>
<h2>予定表 <span class="mut" id="dashCalWeek"></span></h2><div class="cal compact" id="dashCal"></div>
<h2>フラグ代表10銘柄</h2><div id="dashTop"></div>
</section>
<section id="tab-macro" class="tab"><h2>マクロ・金利・準備預金</h2><div class="grid" id="macroGrid"></div><p class="mut" id="reserveNote"></p></section>
<section id="tab-sector" class="tab"><h2>セクター</h2><div class="grid" id="sectorGrid"></div><div id="sectorTop"></div></section>
<section id="tab-cal" class="tab"><h2>予定表 <span class="mut" id="calWeek"></span></h2><div class="cal" id="calGrid"></div><div id="calDetail"></div></section>
<section id="tab-screen" class="tab"><h2>スクリーニング候補</h2><div id="capSection"></div>
<div class="controls"><input id="q" placeholder="ティッカー・社名検索" size="16">
<select id="flt"><option value="">全候補</option><option value="cap">投げ売り反転（確認待ち含む）</option><option value="caplit">投げ売り反転・点灯のみ</option><option value="ig75">点火前スコア75以上（優先確認）</option><option value="ig70">点火前スコア70以上</option><option value="flag">攻め時フラグあり</option><option value="earn14">決算14日以内</option></select>
<select id="srt"><option value="ig">点火前スコア順</option><option value="earn">決算が近い順</option><option value="flag">フラグ数順</option></select>
<span class="mut" id="cnt"></span></div>
<p class="mut" style="margin:2px 0 8px">点火前スコア：<b>75以上</b> 優先してmoomoo確認（過去検証43.6%）／<b>65〜74</b> 要注目（37.8%）／<b>55未満</b> 参考程度（34.7%）※21営業日以内に+15%へ届いた割合</p>
<div id="cands"></div></section>
<section id="tab-bt" class="tab"><h2>フラグ検証</h2><div id="btBody"></div></section>
<p class="mut">読み取り専用の静的版です。指数は連動ETF、恐怖指数はVIX短期先物ETF（VIXY）で代替。フラグ・スコアは推定／代替指標であり、最終確認はmoomooで行ってください。投資助言ではありません。</p>
</main>
<script>
const DATA=__DATA__;
const MOOMOO_IDS=__MOOMOO_IDS__;
const D=DATA.dashboard,BT=DATA.backtest;
function moomooUrl(t){const id=MOOMOO_IDS[t];
 return id?"https://www.moomoo.com/landing?scheme=ftmm%3A%2F%2Fquote%2FstockDetail%2F"+id+"%2F1"
 :"https://www.moomoo.com/ja/stock/"+encodeURIComponent(t)+"-US"}
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const pct=(v,d=2)=>v==null?"—":(v>=0?"+":"")+Number(v).toFixed(d)+"%";
const cls=v=>v==null?"":v>=0?"up":"dn";
function fmtPrice(q){if(q.price==null)return"—";if(q.unit==="pct")return q.price.toFixed(2)+"%";if(q.unit==="trillion")return q.price.toFixed(3)+"兆ドル";if(q.unit==="jpy")return q.price.toFixed(2);return "$"+Number(q.price).toLocaleString(undefined,{maximumFractionDigits:2})}
function spark(sym){
 const s=(D.series[sym]||[]).slice(-30); if(s.length<2)return '<div class="mut">履歴蓄積中</div>';
 const vals=s.flatMap(p=>[p.high,p.low,p.close]).filter(v=>v!=null);
 const mn=Math.min(...vals),mx=Math.max(...vals),rg=(mx-mn)||1,W=120,H=34,bw=W/s.length;
 const y=v=>H-2-((v-mn)/rg)*(H-4); let out="";
 s.forEach((p,i)=>{const x=i*bw+bw/2;
  if(p.open!=null&&p.high!=null){const c=p.close>=p.open?"#2fbf71":"#e5534b";
   out+=`<line x1="${x}" y1="${y(p.high)}" x2="${x}" y2="${y(p.low)}" stroke="${c}"/><rect x="${x-bw*0.32}" y="${y(Math.max(p.open,p.close))}" width="${bw*0.64}" height="${Math.max(1,Math.abs(y(p.open)-y(p.close)))}" fill="${c}"/>`;}
  else out+=`<circle cx="${x}" cy="${y(p.close)}" r="1.4" fill="#6cb6ff"/>`;});
 return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">${out}</svg>`;
}
function lineSpark(sym,ch){
 const s=(D.series[sym]||[]).slice(-30).filter(p=>p.close!=null);
 if(s.length<2)return '<svg viewBox="0 0 68 24"><line x1="2" y1="12" x2="66" y2="12" stroke="#5b6b7d" stroke-dasharray="3 3"/></svg>';
 const vals=s.map(p=>p.close),mn=Math.min(...vals),mx=Math.max(...vals),rg=(mx-mn)||1,W=68,H=24;
 const pts=s.map((p,i)=>`${(i/(s.length-1)*W).toFixed(1)},${(H-2-((p.close-mn)/rg)*(H-4)).toFixed(1)}`).join(" ");
 const c=(ch==null?vals[vals.length-1]>=vals[0]:ch>=0)?"#2fbf71":"#e5534b";
 return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><polygon points="0,${H} ${pts} ${W},${H}" fill="${c}" opacity="0.14"/><polyline points="${pts}" fill="none" stroke="${c}" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
}
function quoteRow(q){const ch=q.unit==="pct"&&q.changePct!=null?(q.changePct>=0?"+":"")+q.changePct.toFixed(2)+"pt":pct(q.changePct);
 const cc=q.changePct==null?"flat":q.changePct>=0?"up":"dn";
 return `<div class="qrow"><div class="qname"><div class="nm">${esc(q.name)}</div><div class="sym">${esc(q.symbol||"")}</div></div><div class="qspark">${lineSpark(q.symbol,q.changePct)}</div><div class="qval"><div class="pr">${fmtPrice(q)}</div><span class="ch ${cc}">${ch}</span></div></div>`}
function cell(q){const ch=q.unit==="pct"&&q.changePct!=null?(q.changePct>=0?"+":"")+q.changePct.toFixed(2)+"pt":pct(q.changePct);
 const link=q.grp==="sectorTop"?`<div><a href="${moomooUrl(q.symbol)}" target="_blank" rel="noopener">moomoo</a></div>`:"";
 return `<div class="cell"><div class="nm">${esc(q.name)}</div><div class="row"><span class="pr">${fmtPrice(q)}</span><span class="ch ${cls(q.changePct)}">${ch}</span></div>${spark(q.symbol)}${q.note?`<div class="mut">${esc(q.note)}</div>`:""}${link}</div>`}
function showTab(name){document.querySelectorAll(".tab").forEach(el=>el.classList.toggle("on",el.id==="tab-"+name));
 document.querySelectorAll("#tabs button").forEach(b=>b.classList.toggle("on",b.dataset.tab===name));
 if(location.hash!=="#"+name)history.replaceState(null,"","#"+name);window.scrollTo(0,0)}
document.querySelectorAll("#tabs button").forEach(b=>b.addEventListener("click",()=>showTab(b.dataset.tab)));
$("gen").textContent="更新: "+new Date(DATA.generatedAt).toLocaleString("ja-JP")+"（静的版）";
$("dashMacro").innerHTML=D.quotes.filter(q=>["macro","rate","reserve"].includes(q.grp)).map(quoteRow).join("");
$("macroGrid").innerHTML=D.quotes.filter(q=>["macro","rate","reserve"].includes(q.grp)).map(cell).join("");
$("reserveNote").textContent=D.reserveNote||"";
$("dashSector").innerHTML=D.quotes.filter(q=>q.grp==="sectorEtf").map(quoteRow).join("");
$("sectorGrid").innerHTML=D.quotes.filter(q=>q.grp==="sectorEtf").map(cell).join("");
const sectors=[...new Set(D.quotes.filter(q=>q.grp==="sectorTop").map(q=>q.sector))];
$("sectorTop").innerHTML=sectors.map(sec=>`<h3>${esc(sec)} 上位</h3><div class="grid">`+
 D.quotes.filter(q=>q.grp==="sectorTop"&&q.sector===sec).slice(0,3).map(cell).join("")+"</div>").join("");
// 予定表
$("dashCalWeek").textContent=$("calWeek").textContent=D.calendarWeek||"";
const notes=[...D.calendarDayNotes].sort((a,b)=>a.date.localeCompare(b.date));
const wd="日月火水木金土";
function dayLabel(ds){const d=new Date(ds+"T00:00:00");return `${d.getMonth()+1}/${d.getDate()}（${wd[d.getDay()]}）`}
function evs(ds){return D.calendar.filter(e=>e.date===ds)}
let calHtml="";
for(let r=0;r<7;r++){for(const c of[0,1]){const n=notes[c*7+r];if(!n){calHtml+='<div class="cell"></div>';continue}
 const es=evs(n.date).slice().sort((a,b)=>(b.importance==="高")-(a.importance==="高")).slice(0,3);
 calHtml+=`<div class="cell"><div class="dt">${dayLabel(n.date)}</div>`+
  (es.length?es.map(e=>`<div class="ev">${e.importance==="高"?'<span class="star">★</span>':""}${esc(e.title)}</div>`).join(""):'<div class="ev mut">主な予定なし</div>')+"</div>";}}
$("calGrid").innerHTML=calHtml;$("dashCal").innerHTML=calHtml;
$("calDetail").innerHTML=notes.map(n=>`<details class="card"><summary><b>${dayLabel(n.date)}</b> <span class="mut">${evs(n.date).length}件</span></summary>`+
 evs(n.date).map(e=>`<div style="margin:8px 0"><b>${esc(e.timeJst||"")} ${esc(e.title)}</b> ${e.importance==="高"?'<span class="star">★</span>':""}<br>
 <span class="mut">市場予想:</span> ${esc(e.consensus||"市場予想なし")}　<span class="mut">影響範囲:</span> ${esc(e.impactScope||"—")}<br>
 <span class="mut">見通し:</span> ${esc(e.impactNote||"—")} ${e.sourceUrl?`<a href="${esc(e.sourceUrl)}" target="_blank" rel="noopener">出典</a>`:""}</div>`).join("")+
 `<p><b>影響まとめ:</b> ${esc(n.summary)}</p></details>`).join("");
// 候補
const today=new Date();today.setHours(0,0,0,0);
function earnDays(c){if(!c.nextEarningsDate)return null;return Math.round((new Date(c.nextEarningsDate+"T00:00:00")-today)/864e5)}
function money(v){if(v==null)return"—";const a=Math.abs(v);if(a>=1e9)return"$"+(v/1e9).toFixed(2)+"B";if(a>=1e6)return"$"+(v/1e6).toFixed(1)+"M";return"$"+v.toLocaleString()}

function capStage(c){const m=c.metrics||{};return c.capitulationStage||m.capitulationStage||null}
function capBasis(c){const m=c.metrics||{};return c.capitulationBasis||m.capitulationBasis||null}
function capLit(c){const st=capStage(c);if(typeof st==="number")return st>=2;const t=String(st||"");return /lit|点灯|confirm/i.test(t)&&!/wait|確認待ち|pending/i.test(t)}
function capWait(c){const st=String(capStage(c)||"");return !!st&&!capLit(c)}
function capLabel(c){return capLit(c)?"投げ売り反転・点灯":"投げ売り反転・確認待ち"}
function capBasisText(c){const b=capBasis(c);if(!b)return"";
 if(typeof b==="string")return b;
 const parts=[];
 const pick=(keys,label,fmt)=>{for(const k of keys){if(b[k]!=null&&b[k]!==""){parts.push(label+(fmt?fmt(b[k]):b[k]));return}}};
 pick(["capitulationDate","eventDate","date","selloffDate","triggerDate"],"投げ売り ");
 pick(["changePct","dayChangePct","dropPct","declinePct"],"当日 ",v=>pct(v,1));
 pick(["volumeRatio","volRatio","volumeMultiple"],"出来高 ",v=>Number(v).toFixed(1)+"倍");
 pick(["drawdown126Pct","drawdownPct","fromHighPct","declineFromHighPct"],"126日高値から ",v=>pct(v,1));
 pick(["confirmDate","confirmedDate","confirmationDate"],"確認 ");
 pick(["confirmSign","confirmType","confirmation","confirmSignal","signal"],"確認サイン ");
 pick(["confirmDeadlineDate","deadline","confirmDeadline","expiryDate","expiresAt","confirmBy"],"確認期限 ");
 pick(["daysSinceConfirm"],"点灯から ",v=>v+"営業日");
 pick(["daysLeft","remainingDays"],"残り ",v=>v+"営業日");
 if(b.note)parts.push(b.note); if(b.summary)parts.push(b.summary); if(b.text)parts.push(b.text);
 if(parts.length)return parts.join("・");
 return Object.entries(b).filter(([k,v])=>v!=null&&typeof v!=="object").map(([k,v])=>k+": "+v).join("・");}
function capBadge(c){if(!capStage(c))return"";
 return `<span class="badge ${capLit(c)?"cap":"capwait"}">${capLabel(c)}</span>`}
function renderCapSection(){
 const list=D.candidates.filter(c=>capStage(c))
  .sort((a,b)=>(capLit(b)-capLit(a))||((b.metrics?.ignitionScore||0)-(a.metrics?.ignitionScore||0)));
 if(!list.length){$("capSection").innerHTML="";return}
 const lit=list.filter(capLit).length,wait=list.length-lit;
 $("capSection").innerHTML=`<div class="capsec"><h3>投げ売り反転 <span class="mut">点灯中 ${lit}銘柄・確認待ち ${wait}銘柄</span></h3>`+
 list.map(c=>{const m=c.metrics||{};
  return `<div class="toprow"><div style="min-width:0"><b>${esc(c.ticker)}</b> <span class="mut">${esc(c.name)}</span><br>${capBadge(c)}<span class="badge">点火前 ${m.ignitionScore??"—"}</span><br><span class="mut">${esc(capBasisText(c))}</span></div>
  <div style="text-align:right;white-space:nowrap"><b>$${m.price??"—"}</b> <span class="${cls(m.changePct)}">${pct(m.changePct)}</span><br><a href="${moomooUrl(c.ticker)}" target="_blank" rel="noopener">moomoo</a></div></div>`}).join("")+
 `<p class="mut" style="margin:6px 0 0">大きく下げた銘柄の投げ売り（急落＋出来高急増）後、5営業日以内の高値圏終値／ポケットピボットで点灯する2段階フラグ。推定指標のため最終確認はmoomooで。</p></div>`;}
function candCard(c){const m=c.metrics||{},ed=earnDays(c);
 const flags=[capBadge(c),m.inflowFlag?`<span class="badge hot">大口流入推定 ${m.inflowScore??""}</span>`:"",
  m.callFlag?'<span class="badge hot">異常コール推定</span>':'<span class="badge">コール要moomoo確認</span>',
  m.contraFlag?'<span class="badge hot">半導体逆行</span>':""].join("");
 const cond=[["評価Buy以上",m.ratingBuy],["2年内3倍超高値",m.cond3x],["1か月で2倍",m.condDoubleMonth],["1年で2倍",m.condDoubleYear],["3か月連続上昇",m.cond3MonthsUp]]
  .filter(x=>x[1]).map(x=>`<span class="badge">${x[0]}</span>`).join("");
 const earn=c.nextEarningsDate?`<span class="badge ${ed<=7?"warn":ed<=14?"hot":""}">決算 ${c.nextEarningsDate}${c.earningsDateEstimated?"（推定）":""} ${esc(c.earningsTiming||"")}・あと${ed}日</span>
  EPS予想 ${c.earningsEpsEstimate??"—"}（前回実績 ${c.earningsPrevEpsActual??"—"}）／売上予想 ${money(c.earningsRevenueEstimate)}（前回 ${money(c.earningsPrevRevenueActual)}）`:"決算 未定／予測なし";
 return `<div class="card"><div class="row"><span><span class="tk">${esc(c.ticker)}</span> ${esc(c.name)}</span>
 <span><b>$${m.price??"—"}</b> <span class="${cls(m.changePct)}">${pct(m.changePct)}</span></span></div>
 <div class="mut">${esc(c.sector||"")}・時価総額 ${money(m.marketCap)}・直近1週出来高 ${m.volumeWeekShares?Number(m.volumeWeekShares).toLocaleString():"—"}株</div>
 <div>点火前スコア <b>${m.ignitionScore??"—"}</b><div class="scorebar"><i style="width:${m.ignitionScore||0}%"></i></div></div>
 <div>${flags}${cond}</div>${capStage(c)?`<div class="mut">${esc(capBasisText(c))}</div>`:""}<div style="margin-top:4px">${earn}</div>
 ${c.revenueSummary?`<div class="mut">${esc(c.revenueSummary)}</div>`:""}
 <div><a href="${moomooUrl(c.ticker)}" target="_blank" rel="noopener">moomooで確認</a></div></div>`}
function renderCands(){const q=$("q").value.toLowerCase(),f=$("flt").value,s=$("srt").value;
 let list=D.candidates.filter(c=>(!q||c.ticker.toLowerCase().includes(q)||(c.name||"").toLowerCase().includes(q)));
 if(f==="cap")list=list.filter(c=>capStage(c));
 if(f==="caplit")list=list.filter(capLit);
 if(f==="ig75")list=list.filter(c=>(c.metrics?.ignitionScore||0)>=75);
 if(f==="ig70")list=list.filter(c=>(c.metrics?.ignitionScore||0)>=70);
 if(f==="flag")list=list.filter(c=>(c.metrics?.flagCount||0)>0);
 if(f==="earn14")list=list.filter(c=>{const d=earnDays(c);return d!=null&&d>=0&&d<=14});
 list.sort((a,b)=>s==="earn"?((earnDays(a)??9999)-(earnDays(b)??9999)):s==="flag"?((b.metrics?.flagCount||0)-(a.metrics?.flagCount||0)):((b.metrics?.ignitionScore||0)-(a.metrics?.ignitionScore||0)));
 $("cnt").textContent=list.length+"銘柄";$("cands").innerHTML=list.map(candCard).join("")||'<p class="mut">該当なし</p>';}
["q","flt","srt"].forEach(id=>$(id).addEventListener("input",renderCands));renderCapSection();renderCands();
// 親ページ代表10銘柄
function topCard(c,i){const m=c.metrics||{},ed=earnDays(c);
 const reasons=[`点火前 ${m.ignitionScore??"—"}`,m.inflowFlag?`大口流入推定 ${m.inflowScore??""}`:"",m.callFlag?"異常コール推定":"",m.contraFlag?"半導体逆行":""].filter(Boolean)
  .map(x=>`<span class="badge hot">${esc(x)}</span>`).join("");
 const earn=c.nextEarningsDate?`決算 ${c.nextEarningsDate}${c.earningsDateEstimated?"（推定）":""}・あと${ed}日`:"決算 未定";
 return `<div class="toprow"><div style="min-width:0"><b>${i+1}. ${esc(c.ticker)}</b> <span class="mut">${esc(c.name)}</span><br>${reasons}<br><span class="mut">${earn}</span></div>
 <div style="text-align:right;white-space:nowrap"><b>$${m.price??"—"}</b> <span class="${cls(m.changePct)}">${pct(m.changePct)}</span><br><a href="${moomooUrl(c.ticker)}" target="_blank" rel="noopener">moomoo</a></div></div>`}
function repCard(r,i){const c=D.candidates.find(x=>x.ticker===r.ticker);
 const ed=c?earnDays(c):null;
 const reasons=(r.reasons||[]).map(x=>`<span class="badge hot">${esc(x)}</span>`).join("");
 const capWaitRep=r.capitulationStage===1||/wait|確認待ち|pending/i.test(String(r.capitulationStage||""));
 const cap=r.capitulationStage?`<span class="badge ${capWaitRep?"capwait":"cap"}">投げ売り反転${capWaitRep?"・確認待ち":"・点灯"}</span>`:(c?capBadge(c):"");
 const earn=r.nextEarningsDate?`決算 ${r.nextEarningsDate}${ed!=null?"・あと"+ed+"日":""}`:"決算 未定";
 return `<div class="toprow"><div style="min-width:0"><b>${i+1}. ${esc(r.ticker)}</b> <span class="mut">${esc(r.name||"")}</span><br>${cap}${reasons}<br><span class="mut">${earn}</span></div>
 <div style="text-align:right;white-space:nowrap"><b>$${r.price??"—"}</b> <span class="${cls(r.changePct)}">${pct(r.changePct)}</span><br><a href="${moomooUrl(r.ticker)}" target="_blank" rel="noopener">moomoo</a></div></div>`}
$("dashTop").innerHTML=(D.representatives&&D.representatives.length)
 ?D.representatives.slice(0,10).map(repCard).join("")
 :D.candidates.slice().sort((a,b)=>(((b.metrics?.ignitionScore||0)+(b.metrics?.flagCount||0)*5)-((a.metrics?.ignitionScore||0)+(a.metrics?.flagCount||0)*5))).slice(0,10).map(topCard).join("");
const initTab=(location.hash||"").slice(1);
if(["dashboard","macro","sector","cal","screen","bt"].includes(initTab))showTab(initTab);
// 検証
function statRow(label,s){if(!s)return"";return `<tr><td>${label}</td><td>${s.n}</td><td>${s.hitRatePct?.toFixed(1)}%</td><td>${pct(s.medianRet21Pct,1)}</td><td>${pct(s.medianMaxGainPct,1)}</td><td>${pct(s.worstRet21Pct,1)}</td></tr>`}
function hitList(title,list,scoreKey){return `<details class="card"><summary><b>${title}</b>（${list.length}件表示）</summary><table>
 <tr><th>銘柄</th><th>日付</th><th>最大上昇</th><th>21日後</th></tr>`+
 list.map(h=>`<tr><td>${esc(h.ticker)} ${esc(h.name)}</td><td>${h.date}</td><td class="up">${pct(h.maxGainPct,1)}</td><td class="${cls(h.ret21Pct)}">${pct(h.ret21Pct,1)}</td></tr>`).join("")+"</table></details>"}
if(BT){const combo={inflow:"大口流入推定のみ",contra:"半導体逆行のみ",both:"両方"};
 $("btBody").innerHTML=`<p class="mut">対象 ${BT.tickersOk}/${BT.tickersTotal}銘柄・シグナル ${BT.signalFrom}〜${BT.signalTo}・21営業日以内に最大+15%以上でヒット。コール買いは履歴を遡れないため対象外。現在の候補で遡るため生存者バイアスがあります。</p>
 <table><tr><th>区分</th><th>件数</th><th>ヒット率</th><th>21日後中央値</th><th>最大上昇中央値</th><th>最悪</th></tr>
 ${statRow("全フラグ",BT.total)}${BT.byCombo.map(x=>statRow(combo[x.combo]||x.combo,x.stats)).join("")}
 ${BT.ignition?statRow("点火前スコア70以上",BT.ignition.stats):""}
 ${BT.ignition?BT.ignition.bands.map(b=>statRow("点火前 "+b.label,b.stats)).join(""):""}
 <tr><td>ベースライン（全日）</td><td>${BT.baseline.n}</td><td>${BT.baseline.hitRatePct.toFixed(1)}%</td><td>${pct(BT.baseline.medianRet21Pct,1)}</td><td>—</td><td>—</td></tr></table>`+
 hitList("ヒット上位",BT.hits||[])+hitList("最悪の外れ",BT.worstMisses||[])+
 (BT.ignition?hitList("点火前スコア ヒット上位",BT.ignition.hits||[])+hitList("点火前スコア 最悪の外れ",BT.ignition.worstMisses||[]):"");
}else $("btBody").innerHTML='<p class="mut">検証結果なし</p>';
</script></body></html>
"""

def main():
    data = (base / "data.json").read_text(encoding="utf-8").replace("</", "<\\/")
    ids_path = base / "moomoo_ids.json"
    ids = ids_path.read_text(encoding="utf-8") if ids_path.exists() else "{}"
    html = TEMPLATE.replace("__DATA__", data).replace("__MOOMOO_IDS__", ids)
    (base / "index.html").write_text(html, encoding="utf-8")
    print("index.html", len(html.encode()))

if __name__ == "__main__":
    main()
