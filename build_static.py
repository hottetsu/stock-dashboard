#!/usr/bin/env python3
"""data.json から単一ファイル index.html を生成する（2タブ＋スクリーニング子タブ構成）。

タブは「ダッシュボード」「スクリーニング」の2つ。
ダッシュボードのハイライト項目・予定表の日付をクリックすると詳細モーダルが開く。
チャート期間はデフォルト3か月、1か月・12か月を選択可で画面内連動。
軸は詳細モーダルのローソク足だけ（右価格軸5目盛り・下日付軸・軸線・横グリッド線）。
ハイライトの簡易線チャートは軸なしで、期間変化はチャートの右に表示する。
フラグ代表10銘柄は行全体クリックで銘柄詳細モーダルが開く（右端に›）。
埋め込み時に series を配列形式へ圧縮し、不要フィールドを落としてサイズを抑える。
"""
import copy
import json
import pathlib

base = pathlib.Path(__file__).parent

TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>株スクリーニング・ダッシュボード</title>
<style>
:root{--bg:#0f141b;--card:#18202b;--card2:#1e2836;--tx:#e8eef5;--mut:#93a3b5;--up:#2fbf71;--dn:#e5534b;--acc:#f0b429;--bd:#2a3647}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;font-size:14px;line-height:1.45}
header{position:sticky;top:0;background:rgba(15,20,27,.95);padding:10px 12px;border-bottom:1px solid var(--bd);z-index:5}
h1{font-size:17px;margin:0}h2{font-size:16px;margin:20px 0 8px}h3{font-size:14px;margin:14px 0 6px}
nav{display:flex;gap:6px;margin-top:8px}nav button{flex:1;color:var(--tx);background:var(--card2);border:1px solid var(--bd);padding:9px 13px;border-radius:16px;font-size:14px;min-height:40px;cursor:pointer}
nav button.on{background:var(--acc);color:#141a22;font-weight:700;border-color:var(--acc)}
.tab{display:none}.tab.on{display:block}
main{max-width:1100px;margin:0 auto;padding:0 10px 40px}.mut{color:var(--mut);font-size:12px}.up{color:var(--up)}.dn{color:var(--dn)}
.period{display:flex;gap:6px;align-items:center;margin:10px 0 2px}
.period button{color:var(--tx);background:var(--card2);border:1px solid var(--bd);padding:6px 14px;border-radius:14px;font-size:13px;min-height:34px;cursor:pointer}
.period button.on{background:var(--acc);color:#141a22;font-weight:700;border-color:var(--acc)}
.qlist{background:var(--card);border:1px solid var(--bd);border-radius:10px;overflow:hidden}
.qrow{display:grid;grid-template-columns:minmax(0,1fr) 118px 80px;align-items:center;gap:6px;padding:4px 8px;border-bottom:1px solid var(--bd);min-height:42px;cursor:pointer}
.qrow:last-child{border-bottom:none}.qrow:active{background:var(--card2)}
.qname{min-width:0}.qname .nm{font-size:13.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qname .sym{font-size:10.5px;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qspark{display:flex;align-items:center;justify-content:flex-end;gap:6px}
.qspark svg{width:66px;height:28px;display:block;flex:none}
.qspark .pc{font-size:11px;font-weight:700;min-width:42px;text-align:right;white-space:nowrap}
.qspark .pc.mut{font-weight:400}
.qval{text-align:right}.qval .pr{font-size:14.5px;font-weight:700;line-height:1.15}
.qval .ch{display:inline-block;font-size:11px;font-weight:700;color:#fff;border-radius:5px;padding:0 5px;line-height:1.5;min-width:52px;text-align:center}
.qval .ch.up{background:var(--up)}.qval .ch.dn{background:var(--dn)}.qval .ch.flat{background:#5b6b7d}
@media(min-width:700px){.qlist{display:grid;grid-template-columns:1fr 1fr}.qrow:nth-child(odd){border-right:1px solid var(--bd)}}
.cal{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.cal .cell{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:5px 8px;min-height:52px;min-width:0;cursor:pointer}
.cal .cell:active{background:var(--card2)}
.cal .dt{font-weight:700;font-size:13px}.ev{font-size:11.5px;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.star{color:var(--acc)}
.toprow{display:flex;justify-content:space-between;gap:8px;align-items:center;background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:6px 10px;margin:4px 0;cursor:pointer}
.toprow:active{background:var(--card2)}
.toprow .chev{color:var(--mut);font-size:20px;line-height:1;flex:none}
.card{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:9px 10px;margin:6px 0}
details.card summary{cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:12.5px}th,td{padding:5px 6px;border-bottom:1px solid var(--bd);text-align:right}th:first-child,td:first-child{text-align:left}
.badge{display:inline-block;background:var(--card2);border:1px solid var(--bd);border-radius:10px;padding:1px 7px;font-size:11px;margin:1px 2px 1px 0}
.badge.hot{border-color:var(--acc);color:var(--acc)}.badge.warn{border-color:var(--dn);color:var(--dn)}
.badge.cap{border-color:#b388ff;color:#cdb2ff;font-weight:700}.badge.capwait{border-color:#6cb6ff;color:#6cb6ff}
.badge.watch{border-color:#2fbf71;color:#2fbf71;font-weight:700}
.memo{border-left:3px solid #2fbf71;padding:2px 0 2px 8px;margin:4px 0}
.capsec{border:1px solid #4a3a6b;border-radius:10px;padding:8px 10px;margin:10px 0;background:#1b1728}.capsec h3{margin:2px 0 6px}
a{color:#6cb6ff}input,select{background:var(--card2);color:var(--tx);border:1px solid var(--bd);border-radius:6px;padding:7px;font-size:13px}
.controls{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.scorebar{height:6px;background:var(--card2);border-radius:3px;overflow:hidden;margin:4px 0}
.scorebar i{display:block;height:100%;background:var(--acc)}
.tk{font-weight:800;font-size:15px}.row{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
#modal{position:fixed;inset:0;background:rgba(0,0,0,.62);display:none;z-index:20;overflow-y:auto}
#modal.on{display:block}
.mbox{background:var(--card);border:1px solid var(--bd);border-radius:14px;max-width:760px;margin:4vh auto;padding:14px 16px 18px;width:calc(100% - 20px)}
.mhead{display:flex;justify-content:space-between;align-items:flex-start;gap:10px}
.mhead h3{margin:0;font-size:17px}
.mclose{background:var(--card2);color:var(--tx);border:1px solid var(--bd);border-radius:50%;width:36px;height:36px;font-size:16px;cursor:pointer;flex:none}
.bigchart svg{width:100%;height:auto;display:block}
.mrow{display:grid;grid-template-columns:minmax(0,1fr) 118px 88px;align-items:center;gap:6px;padding:4px 2px;border-bottom:1px solid var(--bd);cursor:pointer}
.mrow:last-child{border-bottom:none}
.mback{background:var(--card2);color:var(--tx);border:1px solid var(--bd);border-radius:16px;min-height:36px;padding:0 14px;font-size:13px;cursor:pointer;flex:none;display:none}
.mback.on{display:block}
.detailbtn{background:var(--card2);color:var(--tx);border:1px solid var(--bd);border-radius:14px;padding:6px 14px;font-size:13px;min-height:34px;cursor:pointer}
.tk.clickable{cursor:pointer;text-decoration:underline;text-decoration-color:var(--mut);text-underline-offset:3px}
.kv{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;font-size:13px;margin:8px 0}
.kv dt{color:var(--mut)}.kv dd{margin:0}
.subtabs{display:flex;gap:6px;margin:10px 0 4px}
.subtabs button{flex:1;color:var(--tx);background:var(--card2);border:1px solid var(--bd);padding:9px 8px;border-radius:16px;font-size:13.5px;min-height:42px;cursor:pointer}
.subtabs button.on{background:var(--acc);color:#141a22;font-weight:700;border-color:var(--acc)}
.subtabs button .sub{display:block;font-size:11px;font-weight:400;opacity:.85}
.card.cand{cursor:pointer}.card.cand:active{background:var(--card2)}
.rank{display:inline-block;min-width:26px;text-align:center;background:var(--card2);border:1px solid var(--bd);border-radius:8px;padding:1px 5px;font-size:12px;font-weight:700;margin-right:6px}
.badge.off{opacity:.45}
.badge.none{opacity:.65}
.markbtn{background:var(--card2);color:var(--mut);border:1px solid var(--bd);border-radius:14px;padding:5px 12px;font-size:12.5px;min-height:32px;cursor:pointer;white-space:nowrap}
.markbtn.on{color:#141a22;background:#2fbf71;border-color:#2fbf71;font-weight:700}
.fsline{font-size:11.5px;color:var(--mut);margin-top:3px;line-height:1.7}
.fsline b{color:var(--tx);font-weight:600}.fsline .lit{color:var(--acc);font-weight:700}
table.fs td,table.fs th{text-align:left;vertical-align:top}
.markgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(105px,1fr));gap:4px 10px;margin:6px 0;font-size:12.5px}
.markgrid .k{color:var(--mut);font-size:11px;display:block}
</style></head><body>
<header><h1>株スクリーニング・ダッシュボード</h1><div class="mut" id="gen"></div>
<nav id="tabs"><button data-tab="dashboard" class="on">ダッシュボード</button><button data-tab="screen">スクリーニング</button></nav></header>
<main>
<section id="tab-dashboard" class="tab on">
<div class="period" id="periodBar"></div>
<h2>マクロ・金利・準備預金</h2><div class="qlist" id="dashMacro"></div>
<h2>セクター</h2><div class="qlist" id="dashSector"></div>
<h2>予定表 <span class="mut" id="dashCalWeek"></span></h2><div class="cal" id="dashCal"></div>
<h2>フラグ代表10銘柄 <span class="mut">おすすめ順（確認優先度）</span></h2><div id="dashTop"></div>
</section>
<section id="tab-screen" class="tab"><h2>スクリーニング候補</h2>
<div class="subtabs" id="subtabs">
<button data-sub="cap" class="on">投げ売り反転<span class="sub" id="subCapCnt"></span></button>
<button data-sub="ig">点火前スコア<span class="sub" id="subIgCnt"></span></button>
<button data-sub="mark">★ マーク追跡<span class="sub" id="subMarkCnt"></span></button>
</div>
<p class="mut" id="subNote" style="margin:4px 0 0"></p>
<div class="controls"><input id="q" placeholder="ティッカー・社名検索" size="16">
<select id="flt"><option value="">全候補</option>
<option value="watching">監視中（ウォッチリスト）</option>
<option value="inflow">大口流入推定</option>
<option value="call">異常コール推定・点灯</option>
<option value="callconf">異常コール・新規買い確認</option>
<option value="contra">半導体逆行</option>
<option value="cap">投げ売り反転（確認待ち含む）</option>
<option value="caplit">投げ売り反転・点灯のみ</option>
<option value="ig75">点火前スコア75以上（優先確認）</option>
<option value="ig70">点火前スコア70以上</option>
<option value="flag">いずれかのフラグあり</option>
<option value="earn14">決算14日以内</option></select>
<select id="srt"><option value="rec">おすすめ順（確認優先度）</option><option value="cap">投げ売り反転優先</option><option value="ig">点火前スコア順</option><option value="earn">決算が近い順</option><option value="flag">フラグ数順</option></select>
<span class="mut" id="cnt"></span></div>
<p class="mut" style="margin:2px 0 8px"><b>おすすめ順（確認優先度）</b>：点火前スコア×0.6を土台に、投げ売り反転・大口流入推定・半導体逆行・異常コール（点灯とスコア）・決算近接を加味した複合スコア順。買いシグナルではなく、moomooで確認する順番の目安です。<br>点火前スコア：<b>75以上</b> 優先してmoomoo確認（過去検証43.6%）／<b>65〜74</b> 要注目（37.8%）／<b>55未満</b> 参考程度（34.7%）※21営業日以内に+15%へ届いた割合。異常コール推定は確認優先度の上位30銘柄のみ自動取得（対象外・取得不可は明示）。</p>
<div id="cands"></div>
<h2>フラグ検証</h2><div id="btBody"></div>
</section>
<p class="mut">読み取り専用の静的版です。指数は連動ETF、恐怖指数はVIX短期先物ETF（VIXY）で代替。フラグ・スコア・異常コールは推定／代替指標であり（スプレッド・ヘッジ・ロールでも似た形になります）、最終確認はmoomooで行ってください。投資助言ではありません。</p>
</main>
<div id="modal"><div class="mbox"><div class="mhead"><button class="mback" id="mBack">← 戻る</button><h3 id="mTitle" style="flex:1"></h3><button class="mclose" id="mClose">✕</button></div><div id="mBody"></div></div></div>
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
function money(v){if(v==null)return"—";const a=Math.abs(v);if(a>=1e12)return"$"+(v/1e12).toFixed(2)+"T";if(a>=1e9)return"$"+(v/1e9).toFixed(2)+"B";if(a>=1e6)return"$"+(v/1e6).toFixed(1)+"M";return"$"+Math.round(v).toLocaleString()}
// 期間: デフォルト3か月、1か月・12か月選択可、画面内連動
const PERIODS=[[21,"1か月"],[63,"3か月"],[252,"12か月"]];
let curDays=63;
function periodBarHtml(){return '<span class="mut">期間</span>'+PERIODS.map(([d,l])=>`<button data-days="${d}" class="pbtn ${d===curDays?"on":""}">${l}</button>`).join("")}
function renderPeriodBars(){document.querySelectorAll(".period").forEach(el=>{el.innerHTML=periodBarHtml();
 el.querySelectorAll(".pbtn").forEach(b=>b.addEventListener("click",()=>setPeriod(+b.dataset.days)))})}
function setPeriod(d){curDays=d;renderPeriodBars();renderDash();if(modalStack.length)renderModal(modalStack[modalStack.length-1])}
// series: 共通日付＋差分varint(base64)圧縮。{dates,bySym:{sym:{s,b}}}
const seriesCache={};
function decodeOhlc(ent,dates){
 const bin=atob(ent.b),vals=[];let prev=0,i=0;
 while(i<bin.length){let shift=0,result=0,byte;
  do{byte=bin.charCodeAt(i++);result|=(byte&0x7f)<<shift;shift+=7}while(byte&0x80);
  const delta=(result>>>1)^-(result&1);prev+=delta;vals.push(prev===0?null:(prev-1)/10000);}
 const pts=[];
 for(let j=0;j+3<vals.length;j+=4)pts.push({date:dates[(ent.s||0)+j/4],open:vals[j],high:vals[j+1],low:vals[j+2],close:vals[j+3]});
 return pts;}
function seriesAllPts(sym){
 if(sym in seriesCache)return seriesCache[sym];
 const ent=D.series&&D.series.bySym?D.series.bySym[sym]:null;
 const pts=ent?decodeOhlc(ent,D.series.dates):[];
 seriesCache[sym]=pts;return pts;}
function seriesPts(sym){return seriesAllPts(sym).slice(-curDays)}
function periodChange(sym){const p=seriesPts(sym).filter(x=>x.close!=null);
 if(p.length<2)return null;return (p[p.length-1].close/p[0].close-1)*100}
// 軸ラベル用の短縮表記
function fmtAxis(v,unit){
 if(v==null||!isFinite(v))return"—";
 if(unit==="pct")return v.toFixed(2)+"%";
 if(unit==="trillion")return v.toFixed(2);
 const a=Math.abs(v);
 if(a>=10000)return (v/1000).toFixed(a>=100000?0:1).replace(/\.0$/,"")+"k";
 if(a>=1000)return Math.round(v).toLocaleString();
 if(a>=100)return v.toFixed(0);
 if(a>=10)return v.toFixed(1);
 return v.toFixed(2);}
function fmtDateAxis(ds,withYear){
 const p=String(ds||"").split("-");if(p.length<3)return ds||"";
 return (withYear?p[0].slice(2)+"/":"")+Number(p[1])+"/"+Number(p[2]);}
// ハイライト簡易線チャート: 軸なしの小さい線チャート。期間変化はチャートの右に表示
// （軸は詳細モーダルのローソク足だけ）
function lineSpark(sym,ch,unit){
 const s=seriesPts(sym).filter(p=>p.close!=null);
 const W=66,H=28,PT=3,PB=25;
 if(s.length<2)return `<svg viewBox="0 0 ${W} ${H}"><line x1="1" y1="${(PT+PB)/2}" x2="${W-1}" y2="${(PT+PB)/2}" stroke="#5b6b7d" stroke-dasharray="3 3"/></svg><span class="pc mut">履歴蓄積中</span>`;
 const vals=s.map(p=>p.close),mn=Math.min(...vals),mx=Math.max(...vals),rg=(mx-mn)||1;
 const y=v=>PB-((v-mn)/rg)*(PB-PT);
 const pts=s.map((p,i)=>`${(1+i/(s.length-1)*(W-2)).toFixed(1)},${y(p.close).toFixed(1)}`).join(" ");
 const c=(ch==null?vals[vals.length-1]>=vals[0]:ch>=0)?"#2fbf71":"#e5534b";
 const pc=(vals[vals.length-1]/vals[0]-1)*100;
 return `<svg viewBox="0 0 ${W} ${H}"><polygon points="1,${PB} ${pts} ${W-1},${PB}" fill="${c}" opacity="0.14"/><polyline points="${pts}" fill="none" stroke="${c}" stroke-width="1.6" stroke-linejoin="round"/></svg><span class="pc ${pc>=0?"up":"dn"}">${pct(pc,1)}</span>`;
}
// ローソク足: 右価格軸（5目盛り）・下日付軸・軸線・横グリッド線、期間変化は日付軸の右端
function candleChartPts(s,unit){
 if(!s||!s.length)return '<p class="mut">チャートデータ未取得</p>';
 if(s.length<2)return '<p class="mut">履歴蓄積中（データが揃い次第表示）</p>';
 const vals=s.flatMap(p=>[p.high,p.low,p.close]).filter(v=>v!=null);
 const mn=Math.min(...vals),mx=Math.max(...vals),rg=(mx-mn)||1;
 const W=720,H=300,PL=10,PR=596,PT=14,PB=252,bw=(PR-PL)/s.length;
 const y=v=>PB-((v-mn)/rg)*(PB-PT);
 const x=i=>PL+i*bw+bw/2;
 let out="";
 for(let t=0;t<5;t++){const v=mn+rg*t/4,yy=y(v);
  out+=`<line x1="${PL}" y1="${yy.toFixed(1)}" x2="${PR}" y2="${yy.toFixed(1)}" stroke="#2a3647"/><text x="${PR+10}" y="${(yy+7).toFixed(1)}" font-size="20" fill="#93a3b5">${fmtAxis(v,unit)}</text>`;}
 const hasOhlc=s.some(p=>p.open!=null&&p.high!=null);
 if(hasOhlc){
  s.forEach((p,i)=>{const xx=x(i);
   if(p.open!=null&&p.high!=null){const c=p.close>=p.open?"#2fbf71":"#e5534b";
    out+=`<line x1="${xx.toFixed(1)}" y1="${y(p.high).toFixed(1)}" x2="${xx.toFixed(1)}" y2="${y(p.low).toFixed(1)}" stroke="${c}"/><rect x="${(xx-Math.max(.6,bw*0.32)).toFixed(1)}" y="${y(Math.max(p.open,p.close)).toFixed(1)}" width="${Math.max(1.2,bw*0.64).toFixed(1)}" height="${Math.max(1.5,Math.abs(y(p.open)-y(p.close))).toFixed(1)}" fill="${c}"><title>${p.date} 始${p.open} 高${p.high} 安${p.low} 終${p.close}</title></rect>`;}
   else if(p.close!=null)out+=`<circle cx="${xx.toFixed(1)}" cy="${y(p.close).toFixed(1)}" r="3" fill="#6cb6ff"><title>${p.date} ${p.close}</title></circle>`;});
 }else{
  const pts=s.filter(p=>p.close!=null).map(p=>`${x(s.indexOf(p)).toFixed(1)},${y(p.close).toFixed(1)}`).join(" ");
  out+=`<polyline points="${pts}" fill="none" stroke="#6cb6ff" stroke-width="2.5" stroke-linejoin="round"/>`
   +s.filter(p=>p.close!=null).map(p=>`<circle cx="${x(s.indexOf(p)).toFixed(1)}" cy="${y(p.close).toFixed(1)}" r="3" fill="#6cb6ff"><title>${p.date} ${p.close}</title></circle>`).join("");
 }
 out+=`<line x1="${PL}" y1="${PB}" x2="${PR}" y2="${PB}" stroke="#3a4759"/><line x1="${PR}" y1="${PT}" x2="${PR}" y2="${PB}" stroke="#3a4759"/>`;
 const withYear=curDays>63||s[0].date.slice(0,4)!==s[s.length-1].date.slice(0,4);
 const dateIdx=[0,Math.floor((s.length-1)/3),Math.floor(2*(s.length-1)/3),s.length-1];
 out+=dateIdx.map((idx,k)=>{
  const anchor=k===0?"start":k===dateIdx.length-1?"end":"middle";
  return `<text x="${x(idx).toFixed(1)}" y="${PB+32}" font-size="20" fill="#93a3b5" text-anchor="${anchor}">${fmtDateAxis(s[idx].date,withYear)}</text>`}).join("");
 const closes=s.filter(p=>p.close!=null);
 const pc=closes.length<2?null:(closes[closes.length-1].close/closes[0].close-1)*100;
 out+=`<text x="${W-8}" y="${PB+32}" font-size="21" font-weight="700" fill="${pc==null?"#93a3b5":pc>=0?"#2fbf71":"#e5534b"}" text-anchor="end">${pct(pc,1)}</text>`;
 return `<div class="bigchart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="チャート ${esc(s[0].date)}〜${esc(s[s.length-1].date)}">${out}</svg></div>`;
}
function candleChart(sym,unit){return candleChartPts(seriesPts(sym),unit)}
// 候補銘柄OHLC（candidateSeries: 共通日付＋差分varintをbase64圧縮）
const candCache={};
function candPts(ticker){
 if(ticker in candCache)return candCache[ticker];
 const cs=D.candidateSeries,ent=cs&&cs.byTicker?cs.byTicker[ticker]:null;
 if(!ent){candCache[ticker]=null;return null}
 const bin=atob(ent.b),vals=[];let prev=0,i=0;
 while(i<bin.length){let shift=0,result=0,byte;
  do{byte=bin.charCodeAt(i++);result|=(byte&0x7f)<<shift;shift+=7}while(byte&0x80);
  const delta=(result>>>1)^-(result&1);prev+=delta;vals.push(prev===0?null:(prev-1)/100);}
 const pts=[];
 for(let j=0;j+3<vals.length;j+=4)pts.push({date:cs.dates[(ent.s||0)+j/4],open:vals[j],high:vals[j+1],low:vals[j+2],close:vals[j+3]});
 candCache[ticker]=pts;return pts;}
function candChart(ticker){const pts=candPts(ticker);
 if(!pts)return '<p class="mut">チャートデータ未取得（この銘柄はOHLCを取得できませんでした）</p>';
 return candleChartPts(pts.slice(-curDays),"usd");}
function fmtPrice(q){if(q.price==null)return"—";if(q.unit==="pct")return q.price.toFixed(2)+"%";if(q.unit==="trillion")return q.price.toFixed(3)+"兆ドル";if(q.unit==="jpy")return q.price.toFixed(2);return "$"+Number(q.price).toLocaleString(undefined,{maximumFractionDigits:2})}
function quoteRow(q,kind){const ch=q.unit==="pct"&&q.changePct!=null?(q.changePct>=0?"+":"")+q.changePct.toFixed(2)+"pt":pct(q.changePct);
 const cc=q.changePct==null?"flat":q.changePct>=0?"up":"dn";
 return `<div class="qrow" data-kind="${kind}" data-sym="${esc(q.symbol)}"><div class="qname"><div class="nm" title="${esc(q.name)}">${esc(q.name)}</div><div class="sym">${esc(q.symbol||"")}</div></div><div class="qspark">${lineSpark(q.symbol,q.changePct,q.unit)}</div><div class="qval"><div class="pr">${fmtPrice(q)}</div><span class="ch ${cc}">${ch}</span></div></div>`}
function bindRows(root){root.querySelectorAll(".qrow,.mrow").forEach(el=>el.addEventListener("click",()=>{
 const kind=el.dataset.kind,sym=el.dataset.sym;
 if(kind==="sector")openModal({type:"sector",sym});
 else if(D.candidates.some(c=>c.ticker===sym))openModal({type:"cand",ticker:sym});
 else openModal({type:"quote",sym,kind});}))}
// モーダル（階層スタック: 閉じる/戻る/背景/Escは1階層だけ閉じる）
let modalStack=[];
function openModal(state){modalStack.push(state);$("modal").classList.add("on");renderModal(state)}
function closeModal(){modalStack.pop();
 if(!modalStack.length){$("modal").classList.remove("on");return}
 renderModal(modalStack[modalStack.length-1])}
function renderModal(state){
 $("mBack").classList.toggle("on",modalStack.length>1);
 $("modal").scrollTop=0;
 if(state.type==="quote"){const q=D.quotes.find(x=>x.symbol===state.sym)||
   (D.sectorDetails||[]).flatMap(sd=>[...(sd.marketCapTop3||[]),...(sd.weeklyGainersTop3||[])]).find(x=>x.symbol===state.sym);
  if(!q){$("mTitle").textContent=state.sym;$("mBody").innerHTML='<p class="mut">データなし</p>';return}
  $("mTitle").textContent=q.name;
  const tradable=!["USDJPY","BTC-USD"].includes(q.symbol)&&q.unit!=="pct"&&q.unit!=="trillion";
  $("mBody").innerHTML=`<div class="row"><span style="font-size:20px;font-weight:800">${fmtPrice(q)}</span><span class="${cls(q.changePct)}" style="font-weight:700">${pct(q.changePct)}</span></div>
  <div class="period"></div>${candleChart(q.symbol,q.unit)}
  ${q.note?`<p class="mut">${esc(q.note)}</p>`:""}
  ${q.grp==="reserve"&&D.reserveNote?`<p class="mut">${esc(D.reserveNote)}</p>`:""}
  ${q.marketCap?`<p class="mut">時価総額 ${money(q.marketCap)}${q.weeklyReturnPct!=null?"・直近1週間 "+pct(q.weeklyReturnPct,1):""}</p>`:""}
  ${tradable?`<p style="display:flex;gap:12px;align-items:center">${markBtnHtml(q.symbol,q.name,q.price)}<a href="${moomooUrl(q.symbol)}" target="_blank" rel="noopener">moomooで確認</a></p>`:""}`;
 }else if(state.type==="sector"){const sd=(D.sectorDetails||[]).find(x=>x.etf&&x.etf.symbol===state.sym);
  if(!sd){modalStack[modalStack.length-1]={type:"quote",sym:state.sym};renderModal(modalStack[modalStack.length-1]);return}
  $("mTitle").textContent=sd.sector+"セクター";
  const memberRow=q=>`<div class="mrow" data-kind="quote" data-sym="${esc(q.symbol)}"><div class="qname"><div class="nm">${esc(q.symbol)} <span class="mut">${esc(q.name)}</span></div><div class="sym">時価総額 ${money(q.marketCap)}・1週間 <span class="${cls(q.weeklyReturnPct)}">${pct(q.weeklyReturnPct,1)}</span></div></div><div class="qspark">${lineSpark(q.symbol,q.changePct,q.unit)}</div><div class="qval"><div class="pr">${fmtPrice(q)}</div><span class="ch ${q.changePct>=0?"up":"dn"}">${pct(q.changePct)}</span><br>${markBtnHtml(q.symbol,q.name,q.price)}</div></div>`;
  $("mBody").innerHTML=`<div class="row"><span>${esc(sd.etf.name)}</span><span><b>${fmtPrice(sd.etf)}</b> <span class="${cls(sd.etf.changePct)}">${pct(sd.etf.changePct)}</span></span></div>
  <div class="period"></div>${candleChart(sd.etf.symbol,sd.etf.unit)}
  <h3>時価総額上位3社</h3>${(sd.marketCapTop3||[]).map(memberRow).join("")}
  <h3>直近1週間 上昇上位3社</h3>${(sd.weeklyGainersTop3||[]).map(memberRow).join("")}
  <p><a href="${moomooUrl(sd.etf.symbol)}" target="_blank" rel="noopener">moomooで確認（${esc(sd.etf.symbol)}）</a></p>`;
  bindRows($("mBody"));
 }else if(state.type==="cand"){const c=D.candidates.find(x=>x.ticker===state.ticker);
  if(!c){$("mTitle").textContent=state.ticker;$("mBody").innerHTML='<p class="mut">データなし</p>';}
  else{const m=c.metrics||{},ed=earnDays(c);
  $("mTitle").textContent=c.ticker+" "+(c.name||"");
  const flags=watchBadge(c)+capBadge(c)+inflowBadge(c)+callBadge(c)+contraBadge(c);
  const ib=m.ignitionBasis||{};
  const ibLabels={compression:"ボラ圧縮",volume:"出来高の枯れ→膨張",relativeStrength:"相対強度ライン先行",pocketPivot:"ポケットピボット",absorption:"高値圏終値の吸収",floatShort:"浮動株・空売り残高"};
  const ibText=Object.keys(ibLabels).filter(k=>ib[k]!=null)
   .map(k=>`${ibLabels[k]} ${typeof ib[k]==="object"?(ib[k].score??"—"):ib[k]}`).join("／");
  const inf=m.inflowBasis||{};
  const infText=m.inflowScore!=null?`スコア ${m.inflowScore}（上げ/下げ売買代金比 ${inf.upDownDollarRatio!=null?Number(inf.upDownDollarRatio).toFixed(2):"—"}・CMF20 ${inf.cmf20!=null?Number(inf.cmf20).toFixed(3):"—"}・20日騰落 ${pct(inf.ret20Pct,1)}・60日高値から ${pct(inf.drawdown60Pct,1)}）`:"—";
  const contraText=((m.contraBasis||{}).windows||[])
   .map(w=>`${w.label}: 銘柄${pct(w.stockPct,1)} vs SMH${pct(w.smhPct,1)}（差${w.diffPt>=0?"+":""}${Number(w.diffPt).toFixed(1)}pt）`).join("／");
  const cb=callBasisText(c);
  const earn=c.nextEarningsDate?`${c.nextEarningsDate}${c.earningsDateEstimated?"（推定）":""} ${esc(c.earningsTiming||"")}・あと${ed}日／EPS予想 ${c.earningsEpsEstimate??"—"}（前回実績 ${c.earningsPrevEpsActual??"—"}）／売上予想 ${money(c.earningsRevenueEstimate)}（前回 ${money(c.earningsPrevRevenueActual)}）`:"未定／予測なし";
  $("mBody").innerHTML=`<div class="row"><span style="font-size:20px;font-weight:800">$${m.price??"—"}</span><span class="${cls(m.changePct)}" style="font-weight:700">${pct(m.changePct)}</span></div>
  <div class="period"></div>${candChart(c.ticker)}
  <div style="margin-top:8px;display:flex;gap:10px;align-items:center;flex-wrap:wrap"><span>${flags}</span>${markBtnHtml(c.ticker,c.name,m.price)}</div>
  ${flagStatusTable(c)}
  <dl class="kv">
  ${c.memo?`<dt>メモ</dt><dd>${esc(c.memo)}</dd>`:""}
  <dt>セクター</dt><dd>${esc(c.sector||"—")}・時価総額 ${money(m.marketCap)}・直近1週出来高 ${m.volumeWeekShares?Number(m.volumeWeekShares).toLocaleString():"—"}株</dd>
  <dt>おすすめ度</dt><dd>${recText(c)}<br><span class="mut">買いシグナルではなく確認順の目安です。</span></dd>
  <dt>点火前スコア</dt><dd><b>${m.ignitionScore??"—"}</b>${ibText?"（"+esc(ibText)+"）":""}</dd>
  <dt>大口流入推定</dt><dd>${esc(infText)}</dd>
  ${contraText?`<dt>半導体逆行</dt><dd>${esc(contraText)}</dd>`:""}
  ${capStage(c)?`<dt>投げ売り反転</dt><dd>${capLit(c)?"点灯":"確認待ち"}・${esc(capBasisText(c))}</dd>`:""}
  <dt>異常コール推定</dt><dd>${cb?esc(cb):"対象外／データなし（上位30銘柄のみ自動取得）"}</dd>
  <dt>次回決算</dt><dd>${earn}</dd>
  ${c.revenueSummary?`<dt>売上構成</dt><dd>${esc(c.revenueSummary)}</dd>`:""}
  </dl>
  <p class="mut">フラグ・スコア・異常コールは推定／代替指標です。最終確認はmoomooで行ってください。</p>
  <p><a href="${moomooUrl(c.ticker)}" target="_blank" rel="noopener">moomooで確認</a></p>`;}
 }else if(state.type==="day"){const ds=state.date;
  $("mTitle").textContent=dayLabel(ds)+" の予定";
  const n=notes.find(x=>x.date===ds);
  $("mBody").innerHTML=evs(ds).map(e=>`<div style="margin:10px 0"><b>${esc(e.timeJst||"")} ${esc(e.title)}</b> ${e.importance==="高"?'<span class="star">★</span>':""}
   <div class="mut">${esc(e.region||"")} ${esc(e.category||"")}${e.note?"・"+esc(e.note):""}</div>
   <div><span class="mut">市場予想:</span> ${esc(e.consensus||"市場予想なし")}　<span class="mut">影響範囲:</span> ${esc(e.impactScope||"—")}</div>
   <div><span class="mut">影響の見通し:</span> ${esc(e.impactNote||"—")} ${e.sourceUrl?`<a href="${esc(e.sourceUrl)}" target="_blank" rel="noopener">出典</a>`:""}</div></div>`).join("")
   ||'<p class="mut">主な予定なし</p>';
  if(n&&n.summary)$("mBody").innerHTML+=`<p><b>影響まとめ:</b> ${esc(n.summary)}</p>`;
 }
 renderPeriodBars();}
$("mClose").addEventListener("click",closeModal);
$("mBack").addEventListener("click",closeModal);
$("modal").addEventListener("click",e=>{if(e.target.id==="modal")closeModal()});
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeModal()});
// タブ
function showTab(name){document.querySelectorAll(".tab").forEach(el=>el.classList.toggle("on",el.id==="tab-"+name));
 document.querySelectorAll("#tabs button").forEach(b=>b.classList.toggle("on",b.dataset.tab===name));
 if(location.hash!=="#"+name)history.replaceState(null,"","#"+name);window.scrollTo(0,0)}
document.querySelectorAll("#tabs button").forEach(b=>b.addEventListener("click",()=>showTab(b.dataset.tab)));
$("gen").textContent="更新: "+new Date(DATA.generatedAt).toLocaleString("ja-JP")+"（静的版）";
// 予定表
$("dashCalWeek").textContent=D.calendarWeek||"";
const notes=[...(D.calendarDayNotes||[])].sort((a,b)=>a.date.localeCompare(b.date));
const wd="日月火水木金土";
function dayLabel(ds){const d=new Date(ds+"T00:00:00");return `${d.getMonth()+1}/${d.getDate()}（${wd[d.getDay()]}）`}
function evs(ds){return (D.calendar||[]).filter(e=>e.date===ds)}
function renderCal(){let calHtml="";
 for(let r=0;r<7;r++){for(const c of[0,1]){const n=notes[c*7+r];if(!n){calHtml+='<div class="cell"></div>';continue}
  const es=evs(n.date).slice().sort((a,b)=>(b.importance==="高")-(a.importance==="高")).slice(0,3);
  calHtml+=`<div class="cell" data-date="${n.date}"><div class="dt">${dayLabel(n.date)}</div>`+
   (es.length?es.map(e=>`<div class="ev">${e.importance==="高"?'<span class="star">★</span>':""}${esc(e.title)}</div>`).join(""):'<div class="ev mut">主な予定なし</div>')+"</div>";}}
 $("dashCal").innerHTML=calHtml;
 $("dashCal").querySelectorAll(".cell[data-date]").forEach(el=>el.addEventListener("click",()=>openModal({type:"day",date:el.dataset.date})));}

// マーク（静的版はブラウザのlocalStorageに保存。スペース側とは別管理）
const MARK_KEY="stockDashboardMarksV1";
let markState=null;
function loadMarks(){
 if(markState)return markState;
 let st=null;
 try{st=JSON.parse(localStorage.getItem(MARK_KEY)||"null")}catch(e){}
 if(!st||!Array.isArray(st.marks))st={marks:[],seenSeedIds:[]};
 const seen=new Set(st.seenSeedIds||[]);
 (D.marks||[]).forEach(m=>{
  const id=m.id!=null?"id:"+m.id:m.ticker+"|"+m.markedDate;
  if(seen.has(id))return;seen.add(id);
  if(!st.marks.some(x=>x.ticker===m.ticker&&x.markedDate===m.markedDate))
   st.marks.push({ticker:m.ticker,name:m.name||"",markedDate:m.markedDate,
    priceDate:m.priceDate||m.markedDate,basePrice:m.markedPrice,
    unmarkedDate:m.active?null:(m.unmarkedDate||null),memo:m.memo||"",source:"seed"});});
 st.seenSeedIds=[...seen];markState=st;saveMarks();return st;}
function saveMarks(){try{localStorage.setItem(MARK_KEY,JSON.stringify(markState))}catch(e){}}
function activeMark(ticker){return loadMarks().marks.find(m=>m.ticker===ticker&&!m.unmarkedDate)||null}
function latestDataDate(){const d=(D.candidateSeries||{}).dates||[];return d.length?d[d.length-1]:null}
function todayStr(){const d=new Date();return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")}
function markBtnHtml(ticker,name,price){
 const on=!!activeMark(ticker);
 return `<button class="markbtn ${on?"on":""}" data-mark="${esc(ticker)}" data-name="${esc(name||"")}" data-price="${price??""}">${on?"★ マーク中":"☆ マーク"}</button>`}
function toggleMark(ticker,name,price){
 const st=loadMarks(),cur=activeMark(ticker);
 if(cur)cur.unmarkedDate=todayStr();
 else st.marks.push({ticker,name:name||"",markedDate:todayStr(),
  priceDate:latestDataDate()||todayStr(),basePrice:price!=null&&price!==""?Number(price):null,
  unmarkedDate:null,memo:"",source:"local"});
 saveMarks();renderDash();renderCands();
 if(modalStack.length)renderModal(modalStack[modalStack.length-1]);}
document.addEventListener("click",e=>{
 const b=e.target.closest("[data-mark]");if(!b)return;
 e.stopPropagation();toggleMark(b.dataset.mark,b.dataset.name,b.dataset.price);});
function seriesAll(sym){const pts=seriesAllPts(sym);return pts.length?pts:null}
function markBars(ticker){return candPts(ticker)||seriesAll(ticker)}
function computeMark(m){
 const bars=(markBars(m.ticker)||[]).filter(b=>b&&b.date&&b.close!=null);
 const baseDate=m.priceDate||m.markedDate;
 let start=-1;bars.forEach((b,i)=>{if(b.date<=baseDate)start=i});
 if(start<0||m.basePrice==null)return{status:m.unmarkedDate?"解除済み":"追跡中",elapsed:null,
  currentPrice:null,returnPct:null,maxGainPct:null,maxDrawdownPct:null,note:"価格系列が不足しているため追跡計算できません"};
 let end=bars.length-1,final=false;
 if(end-start>=40){end=start+40;final=true}
 if(m.unmarkedDate){let u=start;bars.forEach((b,i)=>{if(b.date<=m.unmarkedDate)u=i});
  if(u<end)end=u;final=false}
 const seg=bars.slice(start+1,end+1);
 const cur=bars[end].close;
 const maxGain=seg.length?Math.max(...seg.map(b=>(b.high??b.close)/m.basePrice-1))*100:null;
 const maxDD=seg.length?Math.min(...seg.map(b=>(b.low??b.close)/m.basePrice-1))*100:null;
 return{status:final?"結果確定（40営業日）":m.unmarkedDate?"解除済み":"追跡中",
  elapsed:end-start,currentPrice:cur,currentDate:bars[end].date,
  returnPct:(cur/m.basePrice-1)*100,maxGainPct:maxGain,maxDrawdownPct:maxDD,note:null};}
function markCard(m){
 const r=computeMark(m),c=D.candidates.find(x=>x.ticker===m.ticker);
 const cell=(k,v)=>`<div><span class="k">${k}</span>${v}</div>`;
 return `<div class="card cand" ${c?`data-cand="${esc(m.ticker)}"`:`data-quote="${esc(m.ticker)}"`}>
 <div class="row"><span><span class="tk">${esc(m.ticker)}</span> ${esc(m.name||(c?c.name:""))}
 <span class="badge ${r.status.startsWith("追跡")?"watch":""}">${r.status}</span></span>
 ${markBtnHtml(m.ticker,m.name,r.currentPrice)}</div>
 <div class="markgrid">
 ${cell("マーク日",esc(m.markedDate)+(m.priceDate&&m.priceDate!==m.markedDate?`<span class="mut">（基準 ${esc(m.priceDate)}）</span>`:""))}
 ${cell("基準価格",m.basePrice!=null?"$"+Number(m.basePrice).toLocaleString(undefined,{maximumFractionDigits:2}):"—")}
 ${cell("現在価格"+(r.currentDate?"（"+esc(r.currentDate)+"）":""),r.currentPrice!=null?"$"+Number(r.currentPrice).toLocaleString(undefined,{maximumFractionDigits:2}):"—")}
 ${cell("騰落率",r.returnPct!=null?`<b class="${cls(r.returnPct)}">${pct(r.returnPct,1)}</b>`:"—")}
 ${cell("マーク後 最大上昇",r.maxGainPct!=null?`<span class="up">${pct(r.maxGainPct,1)}</span>`:"—")}
 ${cell("マーク後 最大下落",r.maxDrawdownPct!=null?`<span class="dn">${pct(r.maxDrawdownPct,1)}</span>`:"—")}
 ${cell("経過",r.elapsed!=null?r.elapsed+" / 40営業日":"—")}
 ${m.unmarkedDate?cell("解除日",esc(m.unmarkedDate)):""}
 </div>
 ${m.memo?`<div class="memo">${esc(m.memo)}</div>`:""}
 ${r.note?`<div class="mut">${esc(r.note)}</div>`:""}
 <div style="margin-top:6px;display:flex;gap:12px;align-items:center"><span class="mut">タップでチャート・詳細</span><a href="${moomooUrl(m.ticker)}" target="_blank" rel="noopener">moomooで確認</a></div></div>`}
// フラグ点灯日時・ステータス（flagStatus）
const FS_LABELS={capitulation:"投げ売り反転",inflow:"大口流入推定",call:"異常コール推定",contra:"半導体逆行",ignition:"点火前スコア"};
const FS_STATUS={lit:"点灯中",waiting:"確認待ち",confirmed:"新規買い確認",quiet:"兆候なし",
 out_of_scope:"対象外",unavailable:"取得不可",none:"該当なし",not_lit:"点灯なし",
 watch:"要注目",candidate:"70以上到達",unknown:"判定不可"};
function fsOf(c){return (c&&c.metrics&&c.metrics.flagStatus)||null}
function fsDetail(key,f){
 const parts=[];
 if(f.litDate)parts.push((key==="ignition"?"到達日 ":"点灯開始 ")+f.litDate);
 if(f.litTradingDays!=null)parts.push(f.litTradingDays+"営業日目");
 if(f.eventDate)parts.push("投げ売り "+f.eventDate);
 if(f.daysSinceEvent!=null&&f.status==="waiting")parts.push("発生から"+f.daysSinceEvent+"営業日");
 if(f.daysSinceLit!=null&&f.status==="lit")parts.push("点灯から"+f.daysSinceLit+"営業日");
 if(f.confirmDeadlineDate)parts.push("確認期限 "+f.confirmDeadlineDate);
 if(key==="call"&&f.asOfDate)parts.push("基準日 "+f.asOfDate);
 return parts.join("・");}
function flagStatusLine(c){
 const fs=fsOf(c);if(!fs)return"";
 const items=Object.keys(FS_LABELS).map(k=>{const f=fs[k]||{};
  const hot=["lit","waiting","confirmed","candidate"].includes(f.status);
  const d=fsDetail(k,f);
  return `<span class="${hot?"lit":""}">${FS_LABELS[k]}: ${FS_STATUS[f.status]||f.status||"—"}${d?"（"+esc(d)+"）":""}</span>`}).join("　");
 return `<div class="fsline">判定基準日 ${esc(fs.asOfDate||"—")}｜${items}</div>`}
function flagStatusTable(c){
 const fs=fsOf(c);if(!fs)return"";
 const rows=Object.keys(FS_LABELS).map(k=>{const f=fs[k]||{};
  const hot=["lit","waiting","confirmed","candidate"].includes(f.status);
  return `<tr><td><b>${FS_LABELS[k]}</b></td><td class="${hot?"star":""}">${FS_STATUS[f.status]||f.status||"—"}</td>
  <td>${esc(fsDetail(k,f)||"—")}</td><td class="mut">${esc((D.flagWindows||{})[k]||f.window||"—")}</td></tr>`}).join("");
 return `<h3>フラグ点灯ステータス <span class="mut">判定基準日 ${esc(fs.asOfDate||"—")}</span></h3>
 <table class="fs"><tr><th>フラグ</th><th>ステータス</th><th>点灯日時・経過</th><th>判定窓</th></tr>${rows}</table>`}
// 候補
const today=new Date();today.setHours(0,0,0,0);
function earnDays(c){if(!c.nextEarningsDate)return null;return Math.round((new Date(c.nextEarningsDate+"T00:00:00")-today)/864e5)}
function capStage(c){return (c.metrics||{}).capitulationStage||0}
function capLit(c){return capStage(c)>=2}
function capBasisText(c){const b=(c.metrics||{}).capitulationBasis;if(!b)return"";
 if(typeof b==="string")return b;const parts=[];
 const pick=(keys,label,fmt)=>{for(const k of keys){if(b[k]!=null&&b[k]!==""){parts.push(label+(fmt?fmt(b[k]):b[k]));return}}};
 pick(["capitulationDate","eventDate","date","selloffDate","triggerDate"],"投げ売り ");
 pick(["changePct","dayChangePct","dropPct","declinePct"],"当日 ",v=>pct(v,1));
 pick(["volumeRatio","volRatio","volumeMultiple"],"出来高 ",v=>Number(v).toFixed(1)+"倍");
 pick(["drawdown126Pct","drawdownPct","fromHighPct","declineFromHighPct"],"126日高値から ",v=>pct(v,1));
 pick(["confirmDate","confirmedDate","confirmationDate"],"確認 ");
 pick(["confirmSign","confirmType","confirmation","confirmSignal","signal"],"確認サイン ");
 pick(["confirmDeadlineDate","deadline","confirmDeadline","expiryDate","expiresAt","confirmBy"],"確認期限 ");
 pick(["daysSinceConfirm"],"点灯から ",v=>v+"営業日");
 if(b.note)parts.push(b.note);if(b.summary)parts.push(b.summary);
 return parts.join("・");}
function capBadge(c){if(!capStage(c))return '<span class="badge none">投げ売り反転・該当なし</span>';
 return `<span class="badge ${capLit(c)?"cap":"capwait"}">投げ売り反転・${capLit(c)?"点灯":"確認待ち"}</span>`}
function inflowBadge(c){const m=c.metrics||{};
 return m.inflowFlag?`<span class="badge hot">大口流入推定・点灯 ${m.inflowScore??""}</span>`
 :`<span class="badge none">大口流入推定・—${m.inflowScore!=null?" "+m.inflowScore:""}</span>`}
function contraBadge(c){const m=c.metrics||{};
 return m.contraFlag?'<span class="badge hot">半導体逆行・点灯</span>':'<span class="badge none">半導体逆行・—</span>'}
function callInfo(c){const m=c.metrics||{},ca=m.callAuto||{};
 return {status:ca.status||(m.callFlag?"lit":null),ca,score:m.callScore}}
function callBadge(c){const {status,score}=callInfo(c);
 if(status==="lit")return `<span class="badge hot">異常コール推定・点灯${score!=null?" "+score:""}</span>`;
 if(status==="confirmed")return `<span class="badge hot">異常コール・新規買い確認${score!=null?" "+score:""}</span>`;
 if(status==="quiet")return `<span class="badge">異常コールなし（取得済み）</span>`;
 if(status==="unavailable")return `<span class="badge warn">異常コール取得不可</span>`;
 if(status==="out_of_scope")return `<span class="badge">コール対象外（上位30銘柄のみ取得）</span>`;
 return `<span class="badge">コール要moomoo確認</span>`}
function callBasisText(c){const {status,ca}=callInfo(c);
 if(!ca||status==="out_of_scope")return"";
 const parts=[];
 if(ca.asOf)parts.push(ca.asOf+"時点");
 if(ca.source)parts.push(ca.source);
 (ca.contracts||[]).filter(x=>x.candidate).slice(0,3).forEach(x=>{
  parts.push(`${x.expiry} $${x.strike}C 出来高${Number(x.volume).toLocaleString()}/建玉${Number(x.openInterest).toLocaleString()}（比${x.volumeOiRatio!=null?Number(x.volumeOiRatio).toFixed(2):"—"}）推定プレミアム${money(x.premium)}${x.confirmedNewBuying?"・建玉増で新規買い確認":""}${x.openInterestChange!=null?"・建玉変化"+(x.openInterestChange>=0?"+":"")+Number(x.openInterestChange).toLocaleString():""}`)});
 if(ca.totalCallPremium!=null)parts.push("コール推定プレミアム合計"+money(ca.totalCallPremium));
 if(ca.callPutPremiumRatio!=null)parts.push("コール/プット比"+Number(ca.callPutPremiumRatio).toFixed(1));
 if(ca.note)parts.push(ca.note);
 return parts.join("・");}
function watchBadge(c){return c.status==="watching"?'<span class="badge watch">監視中</span>':""}
function recScore(c){return c.recommendScore??((c.metrics||{}).ignitionScore||0)*0.6}
function recText(c){const b=c.recommendBreakdown||{};
 const labels={ignition:"点火前×0.6",capitulation:"投げ売り反転",inflow:"大口流入推定",contra:"半導体逆行",callStatus:"異常コール点灯",callScore:"異常コールスコア",earnings:"決算近接"};
 const parts=Object.keys(labels).filter(k=>b[k]).map(k=>`${labels[k]} +${Number(b[k]).toFixed(1)}`);
 const reasons=(c.recommendReasons||[]).join("／");
 return `おすすめ度 <b>${Number(recScore(c)).toFixed(1)}</b>${parts.length?"（"+parts.join("・")+"）":""}${reasons?`<br><span class="mut">理由: ${esc(reasons)}</span>`:""}`}
function candCard(c,rank){const m=c.metrics||{},ed=earnDays(c);
 const flags=watchBadge(c)+capBadge(c)+inflowBadge(c)+callBadge(c)+contraBadge(c);
 const cond=[["評価Buy以上",m.ratingBuy],["2年内3倍超高値",m.cond3x],["1か月で2倍",m.condDoubleMonth],["1年で2倍",m.condDoubleYear],["3か月連続上昇",m.cond3MonthsUp]]
  .map(x=>`<span class="badge ${x[1]?"":"off"}">${x[1]?"✓ ":""}${x[0]}</span>`).join("");
 const earn=c.nextEarningsDate?`<span class="badge ${ed<=7?"warn":ed<=14?"hot":""}">決算 ${c.nextEarningsDate}${c.earningsDateEstimated?"（推定）":""} ${esc(c.earningsTiming||"")}・あと${ed}日</span>
  EPS予想 ${c.earningsEpsEstimate??"—"}（前回実績 ${c.earningsPrevEpsActual??"—"}）／売上予想 ${money(c.earningsRevenueEstimate)}（前回 ${money(c.earningsPrevRevenueActual)}）`:"決算 未定／予測なし";
 const cb=callBasisText(c);
 return `<div class="card cand" data-cand="${esc(c.ticker)}"><div class="row"><span><span class="rank">${rank}</span><span class="tk">${esc(c.ticker)}</span> ${esc(c.name)}</span>
 <span><b>$${m.price??"—"}</b> <span class="${cls(m.changePct)}">${pct(m.changePct)}</span></span></div>
 <div class="mut">${esc(c.sector||"")}・時価総額 ${money(m.marketCap)}・直近1週出来高 ${m.volumeWeekShares?Number(m.volumeWeekShares).toLocaleString():"—"}株</div>
 <div>${recText(c)}</div>
 <div>点火前スコア <b>${m.ignitionScore??"—"}</b><div class="scorebar"><i style="width:${m.ignitionScore||0}%"></i></div></div>
 <div>${flags}</div>
 ${c.memo?`<div class="memo">${esc(c.memo)}</div>`:""}
 <div>${cond}</div>
 ${capStage(c)?`<div class="mut">投げ売り反転: ${esc(capBasisText(c))}</div>`:""}
 ${flagStatusLine(c)}
 ${cb?`<div class="mut">異常コール根拠: ${esc(cb)}</div>`:""}
 <div style="margin-top:4px">${earn}</div>
 ${c.revenueSummary?`<div class="mut">${esc(c.revenueSummary)}</div>`:""}
 <div style="margin-top:6px;display:flex;gap:12px;align-items:center"><span class="mut">タップでチャート・詳細</span>${markBtnHtml(c.ticker,c.name,m.price)}<a href="${moomooUrl(c.ticker)}" target="_blank" rel="noopener">moomooで確認</a></div></div>`}
let curSub="cap";
function capSort(a,b){const mof=c=>c.metrics||{};
 return (capLit(b)-capLit(a))||(capStage(b)-capStage(a))
  ||(((mof(b).ignitionScore||0))-((mof(a).ignitionScore||0)))}
function renderSubCounts(){
 const lit=D.candidates.filter(capLit).length;
 const wait=D.candidates.filter(c=>capStage(c)&&!capLit(c)).length;
 const ig75=D.candidates.filter(c=>((c.metrics||{}).ignitionScore||0)>=75).length;
 const ig70=D.candidates.filter(c=>((c.metrics||{}).ignitionScore||0)>=70).length;
 $("subCapCnt").textContent=`点灯 ${lit}・確認待ち ${wait}`;
 $("subIgCnt").textContent=`75以上 ${ig75}・70以上 ${ig70}`;
 const marks=loadMarks().marks;
 const tracking=marks.filter(m=>computeMark(m).status==="追跡中").length;
 $("subMarkCnt").textContent=`追跡中 ${tracking}・履歴/確定 ${marks.length-tracking}`;
 $("subNote").textContent=curSub==="mark"
  ?"★マークした銘柄を約2か月（40営業日）追跡します。マークはこのブラウザに保存され、スペース側の監視中とは別管理です（初回はAMPX・OKLOを取り込み済み）。途中で外しても履歴として残ります。"
  :curSub==="cap"
  ?"大きく下げた銘柄の投げ売り（急落＋出来高急増）後、5営業日以内の高値圏終値／ポケットピボットで点灯する2段階フラグの対象銘柄。デフォルトはおすすめ順（確認優先度）。推定指標のため最終確認はmoomooで。"
  :"全候補をデフォルトでおすすめ順（確認優先度）に表示。点火前スコア75以上が優先確認、65〜74が要注目（下の凡例参照）。";
 document.querySelectorAll("#subtabs button").forEach(b=>b.classList.toggle("on",b.dataset.sub===curSub));}
function setSub(sub){curSub=sub;$("srt").value="rec";renderCands()}
document.querySelectorAll("#subtabs button").forEach(b=>b.addEventListener("click",()=>setSub(b.dataset.sub)));
function renderCands(){renderSubCounts();
 const q=$("q").value.toLowerCase(),f=$("flt").value,s=$("srt").value;
 if(curSub==="mark"){
  const list=loadMarks().marks.filter(m=>!q||m.ticker.toLowerCase().includes(q)||(m.name||"").toLowerCase().includes(q))
   .slice().sort((a,b)=>(!!a.unmarkedDate-!!b.unmarkedDate)||String(b.markedDate).localeCompare(String(a.markedDate)));
  $("cnt").textContent=list.length+"銘柄";
  $("cands").innerHTML=list.map(markCard).join("")||'<p class="mut">マークした銘柄はまだありません。各銘柄の「☆ マーク」ボタンで追加できます。</p>';
  return;}
 let list=D.candidates.filter(c=>(curSub!=="cap"||capStage(c)||f==="watching")
  &&(!q||c.ticker.toLowerCase().includes(q)||(c.name||"").toLowerCase().includes(q)));
 const mof=c=>c.metrics||{};
 if(f==="watching")list=list.filter(c=>c.status==="watching");
 if(f==="inflow")list=list.filter(c=>mof(c).inflowFlag);
 if(f==="call")list=list.filter(c=>["lit","confirmed"].includes(callInfo(c).status));
 if(f==="callconf")list=list.filter(c=>callInfo(c).status==="confirmed");
 if(f==="contra")list=list.filter(c=>mof(c).contraFlag);
 if(f==="cap")list=list.filter(c=>capStage(c));
 if(f==="caplit")list=list.filter(capLit);
 if(f==="ig75")list=list.filter(c=>(mof(c).ignitionScore||0)>=75);
 if(f==="ig70")list=list.filter(c=>(mof(c).ignitionScore||0)>=70);
 if(f==="flag")list=list.filter(c=>(mof(c).flagCount||0)>0||capStage(c));
 if(f==="earn14")list=list.filter(c=>{const d=earnDays(c);return d!=null&&d>=0&&d<=14});
 list.sort((a,b)=>s==="rec"?((recScore(b)-recScore(a))||(((mof(b).ignitionScore||0))-((mof(a).ignitionScore||0)))):s==="cap"?capSort(a,b):s==="earn"?((earnDays(a)??9999)-(earnDays(b)??9999)):s==="flag"?(((mof(b).flagCount||0)+(capLit(b)?1:0))-((mof(a).flagCount||0)+(capLit(a)?1:0))):((mof(b).ignitionScore||0)-(mof(a).ignitionScore||0)));
 $("cnt").textContent=list.length+"銘柄";
 $("cands").innerHTML=list.map((c,i)=>candCard(c,i+1)).join("")||'<p class="mut">該当なし</p>';}
["q","flt","srt"].forEach(id=>$(id).addEventListener("input",renderCands));
document.addEventListener("click",e=>{
 if(e.target.closest("a,button,select,input,summary"))return;
 const el=e.target.closest("[data-cand]");
 if(el){openModal({type:"cand",ticker:el.dataset.cand});return}
 const qel=e.target.closest("[data-quote]");
 if(qel)openModal({type:"quote",sym:qel.dataset.quote});});
// 親ページ代表10銘柄
function repCard(r,i){const c=D.candidates.find(x=>x.ticker===r.ticker);
 const ed=c?earnDays(c):null;
 const reasons=(r.reasons||[]).map(x=>`<span class="badge hot">${esc(x)}</span>`).join("");
 const cap=r.capitulationStage?`<span class="badge ${r.capitulationStage>=2?"cap":"capwait"}">投げ売り反転${r.capitulationStage>=2?"・点灯":"・確認待ち"}</span>`:(c&&capStage(c)?capBadge(c):"");
 const call=r.callStatus==="lit"?`<span class="badge hot">異常コール推定・点灯${r.callScore!=null?" "+r.callScore:""}</span>`
  :r.callStatus==="confirmed"?`<span class="badge hot">異常コール・新規買い確認</span>`:"";
 const earn=r.nextEarningsDate?`決算 ${r.nextEarningsDate}${ed!=null?"・あと"+ed+"日":""}`:"決算 未定";
 return `<div class="toprow" data-cand="${esc(r.ticker)}"><div style="min-width:0;flex:1"><b>${i+1}. <span class="tk">${esc(r.ticker)}</span></b> <span class="mut">${esc(r.name||"")}</span><br>${c?watchBadge(c):""}${cap}${call}${reasons}<br><span class="mut">おすすめ度 ${r.recommendScore!=null?Number(r.recommendScore).toFixed(1):"—"}・${earn}</span></div>
 <div style="text-align:right;white-space:nowrap"><b>$${r.price??"—"}</b> <span class="${cls(r.changePct)}">${pct(r.changePct)}</span><br>${markBtnHtml(r.ticker,r.name,r.price)} <a href="${moomooUrl(r.ticker)}" target="_blank" rel="noopener">moomoo</a></div><span class="chev">›</span></div>`}
function renderDash(){
 $("dashMacro").innerHTML=D.quotes.filter(q=>["macro","rate","reserve"].includes(q.grp)).map(q=>quoteRow(q,"quote")).join("");
 $("dashSector").innerHTML=D.quotes.filter(q=>q.grp==="sectorEtf").map(q=>quoteRow(q,"sector")).join("");
 bindRows($("dashMacro"));bindRows($("dashSector"));
 renderCal();
 $("dashTop").innerHTML=(D.representatives||[]).slice(0,10).map(repCard).join("");}
renderPeriodBars();renderDash();renderCands();
// 検証（スクリーニングタブ内）
function statRow(label,s){if(!s)return"";return `<tr><td>${label}</td><td>${s.n}</td><td>${s.hitRatePct?.toFixed(1)}%</td><td>${pct(s.medianRet21Pct,1)}</td><td>${pct(s.medianMaxGainPct,1)}</td><td>${pct(s.worstRet21Pct,1)}</td></tr>`}
function hitList(title,list){return `<details class="card"><summary><b>${title}</b>（${list.length}件表示）</summary><table>
 <tr><th>銘柄</th><th>日付</th><th>最大上昇</th><th>21日後</th></tr>`+
 list.map(h=>`<tr><td>${esc(h.ticker)} ${esc(h.name)}</td><td>${h.date}</td><td class="up">${pct(h.maxGainPct,1)}</td><td class="${cls(h.ret21Pct)}">${pct(h.ret21Pct,1)}</td></tr>`).join("")+"</table></details>"}
if(BT){const combo={inflow:"大口流入推定のみ",contra:"半導体逆行のみ",both:"両方"};
 $("btBody").innerHTML=`<p class="mut">対象 ${BT.tickersOk}/${BT.tickersTotal}銘柄・シグナル ${BT.signalFrom}〜${BT.signalTo}・21営業日以内に最大+15%以上でヒット。コール買いは履歴を遡れないため対象外。現在の候補で遡るため生存者バイアスがあります。</p>
 <table><tr><th>区分</th><th>件数</th><th>ヒット率</th><th>21日後中央値</th><th>最大上昇中央値</th><th>最悪</th></tr>
 ${statRow("全フラグ",BT.total)}${(BT.byCombo||[]).map(x=>statRow(combo[x.combo]||x.combo,x.stats)).join("")}
 ${BT.ignition?statRow("点火前スコア70以上",BT.ignition.stats):""}
 ${BT.ignition?(BT.ignition.bands||[]).map(b=>statRow("点火前 "+b.label,b.stats)).join(""):""}
 <tr><td>ベースライン（全日）</td><td>${BT.baseline.n}</td><td>${BT.baseline.hitRatePct.toFixed(1)}%</td><td>${pct(BT.baseline.medianRet21Pct,1)}</td><td>—</td><td>—</td></tr></table>`+
 hitList("ヒット上位",BT.hits||[])+hitList("最悪の外れ",BT.worstMisses||[])+
 (BT.ignition?hitList("点火前スコア ヒット上位",BT.ignition.hits||[])+hitList("点火前スコア 最悪の外れ",BT.ignition.worstMisses||[]):"");
}else $("btBody").innerHTML='<p class="mut">検証結果なし</p>';
const initTab=(location.hash||"").slice(1);
if(initTab==="screen-mark"){showTab("screen");setSub("mark")}
else if(initTab==="screen-ig"){showTab("screen");setSub("ig")}
else if(initTab==="screen"||initTab==="screen-cap"||initTab==="bt")showTab("screen");
else if(["dashboard","macro","sector","cal"].includes(initTab))showTab("dashboard");
</script></body></html>
"""


def _round(obj, nd=3):
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, dict):
        return {k: _round(v, nd) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round(v, nd) for v in obj]
    return obj


def compact(data):
    """埋め込み用に圧縮する。data.json 自体は元の形のまま残す。"""
    data = copy.deepcopy(data)
    dash = data.get("dashboard") or {}
    # series を共通日付＋差分varint(base64)へ圧縮（値は1/10000単位、0=null）
    import base64 as _b64s
    def _enc4(ohlc):
        out = bytearray(); prev = 0
        for v in ohlc:
            cur = 0 if v is None else int(round(v * 10000)) + 1
            delta = cur - prev; prev = cur
            zz = (delta << 1) if delta >= 0 else ((-delta << 1) - 1)
            while True:
                b = zz & 0x7F; zz >>= 7
                if zz: out.append(b | 0x80)
                else: out.append(b); break
        return _b64s.b64encode(bytes(out)).decode()
    raw_series = dash.get("series") or {}
    all_dates = sorted({p.get("date") for pts in raw_series.values() for p in pts if p.get("date")})
    date_idx = {d: i for i, d in enumerate(all_dates)}
    by_sym = {}
    for sym, pts in raw_series.items():
        if not pts:
            continue
        start = date_idx.get(pts[0].get("date"), 0)
        end = date_idx.get(pts[-1].get("date"), start)
        by_date = {p.get("date"): p for p in pts}
        flat = []
        for d in all_dates[start:end + 1]:
            p = by_date.get(d) or {}
            flat.extend(p.get(k) for k in ("open", "high", "low", "close"))
        by_sym[sym] = {"s": start, "b": _enc4(flat)}
    dash["series"] = {"dates": all_dates, "bySym": by_sym}
    # candidateSeries を差分varint+base64へ圧縮（値はセント単位、0=null）
    cs = dash.get("candidateSeries") or {}
    if cs.get("byTicker"):
        import base64 as _b64
        def _enc(ohlc):
            out = bytearray(); prev = 0
            for v in ohlc:
                cur = 0 if v is None else int(round(v * 100)) + 1
                delta = cur - prev; prev = cur
                zz = (delta << 1) ^ (delta >> 63) if delta >= 0 else ((-delta << 1) - 1)
                while True:
                    b = zz & 0x7F; zz >>= 7
                    if zz: out.append(b | 0x80)
                    else: out.append(b); break
            return _b64.b64encode(bytes(out)).decode()
        dash["candidateSeries"] = {
            "dates": cs.get("dates", []),
            "byTicker": {t: {"s": e.get("start", 0), "b": _enc(e.get("ohlc", []))}
                         for t, e in cs["byTicker"].items()},
        }
    # flagStatus の判定窓は全銘柄共通なので1か所に集約する
    windows = {}
    for c in dash.get("candidates") or []:
        fs = ((c.get("metrics") or {}).get("flagStatus") or {})
        for k, v in fs.items():
            if isinstance(v, dict) and v.get("window"):
                windows.setdefault(k, v["window"])
                v.pop("window", None)
            if isinstance(v, dict):
                v.pop("fetchedAt", None)
                fs[k] = {kk: vv for kk, vv in v.items() if vv is not None}
        c.pop("mark", None)
        if not c.get("marked"):
            c.pop("marked", None)
    for r in dash.get("representatives") or []:
        r.pop("flagStatus", None)
    if windows:
        dash["flagWindows"] = windows
    # 重複・不要フィールドを落とす
    dash.pop("backtestResult", None)
    dash.pop("status", None)
    dash["quotes"] = [q for q in dash.get("quotes", []) if q.get("grp") != "sectorMember"]
    for sd in dash.get("sectorDetails") or []:
        sd.pop("members", None)
    for r in dash.get("representatives") or []:
        r.pop("recommendBreakdown", None)
        r.pop("rankScore", None)
    for c in dash.get("candidates") or []:
        rb = c.get("recommendBreakdown")
        if isinstance(rb, dict):
            c["recommendBreakdown"] = {k: v for k, v in rb.items() if v}
        if not c.get("recommendReasons"):
            c.pop("recommendReasons", None)
        if c.get("status") in (None, "candidate"):
            c.pop("status", None)
        if not c.get("memo"):
            c.pop("memo", None)
        for k in ("callNote", "callSourceUrl",
                  "moomooChecked", "ratingSourceUrl",
                  "earningsSourceUrl", "revenueSourceUrl", "inflowSourceUrl",
                  "inflowNote", "floatShares", "shortInterestDate",
                  "shortPercentFloat", "shortRatio", "rating"):
            c.pop(k, None)
        m = c.get("metrics")
        if m:
            m.pop("asOf", None)
            # 点火前スコアの根拠は要素別スコアだけ残す
            ib = m.get("ignitionBasis")
            if isinstance(ib, dict):
                m["ignitionBasis"] = {
                    k: (v.get("score") if isinstance(v, dict) else v)
                    for k, v in ib.items() if k != "floatUnknown"
                }
            for k in ("turnoverPctPerDay", "high2yRatio", "checked", "passed"):
                m.pop(k, None)
            inf = m.get("inflowBasis")
            if isinstance(inf, dict):
                m["inflowBasis"] = {k: inf[k] for k in
                    ("upDownDollarRatio", "cmf20", "ret20Pct", "drawdown60Pct")
                    if k in inf}
            cb2 = m.get("contraBasis")
            if isinstance(cb2, dict):
                m["contraBasis"] = {"windows": [
                    {k: (round(v, 1) if isinstance(v, float) else v) for k, v in w.items()}
                    for w in cb2.get("windows", [])]}
            ca = m.get("callAuto")
            if isinstance(ca, dict) and ca.get("status") == "out_of_scope":
                m["callAuto"] = {"status": "out_of_scope"}
            elif isinstance(ca, dict):
                m["callAuto"] = {k: ca[k] for k in
                    ("status", "asOf", "source", "totalCallPremium",
                     "callPutPremiumRatio", "note") if k in ca}
                m["callAuto"]["contracts"] = [
                    {k: ct[k] for k in ("candidate", "expiry", "strike", "volume",
                     "openInterest", "volumeOiRatio", "premium",
                     "confirmedNewBuying", "openInterestChange") if k in ct}
                    for ct in ca.get("contracts") or []]
    # 検証リストは上位だけ
    bt = data.get("backtest")
    if bt:
        bt["hits"] = (bt.get("hits") or [])[:50]
        bt["worstMisses"] = (bt.get("worstMisses") or [])[:30]
        if bt.get("ignition"):
            bt["ignition"]["hits"] = (bt["ignition"].get("hits") or [])[:50]
            bt["ignition"]["worstMisses"] = (bt["ignition"].get("worstMisses") or [])[:30]
    return _round(data)


def main():
    raw = json.loads((base / "data.json").read_text(encoding="utf-8"))
    data = json.dumps(compact(raw), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    ids_path = base / "moomoo_ids.json"
    ids = ids_path.read_text(encoding="utf-8") if ids_path.exists() else "{}"
    html = TEMPLATE.replace("__DATA__", data).replace("__MOOMOO_IDS__", ids)
    (base / "index.html").write_text(html, encoding="utf-8")
    print("index.html", len(html.encode()))


if __name__ == "__main__":
    main()
