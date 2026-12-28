// The figures and sentences for any two dates, from the published files. Rules: docs/index-spec.md, "A visitor's own dates".
// It gives the browser the same things page.py works out for the set periods, and tests/test_dates.py compares the two.
// X is the page's own data. `files` holds the text of series.csv, currencies.csv and weights.csv.
function ownDates(X,files){
const parse=t=>{const[h,...r]=t.trim().split(/\r?\n/).map(l=>l.split(","));return{h,r}},{abs,log,exp,min,max}=Math,sum=a=>a.reduce((s,v)=>s+v,0),r2=v=>+v.toFixed(2)+0;
const S=parse(files.series),C=parse(files.currencies),last=S.r.findIndex(r=>r[0]==X.date);
if(last<1||S.r.some((r,i)=>i<=last&&r[0]!=C.r[i]?.[0]))throw Error("the files do not match the page");
const dates=S.r.slice(0,last+1).map(r=>r[0]),column=(T,n)=>{const j=T.h.indexOf(n);return dates.map((_,i)=>j<0||!T.r[i][j]?null:+T.r[i][j])},seen={},level=c=>seen[c]??=column(C,c),series=n=>seen["index "+n]??=column(S,n);
const W=parse(files.weights),at=Object.fromEntries(W.h.map((n,j)=>[n,j])),steps=[];
for(const r of W.r)if(r[at.series]=="dollar"&&r[at.effective]<=X.date){let s=steps.find(s=>s.from==r[at.effective]);if(!s)steps.push(s={from:r[at.effective],w:{},g:{}});s.w[r[at.currency]]=+r[at.weight_percent];s.g[r[at.currency]]=r[at.group]}
steps.sort((a,b)=>a.from<b.from?-1:1);
const name=c=>X.currencies[c]?.name??X.left[c],before=(a,d)=>{let i=a.length-1;while(i>=0&&a[i]>d)i--;return i},pct=(v,a,b)=>100*(v[b]/v[a]-1);
const M="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "),day=d=>`${+d.slice(8)} ${M[+d.slice(5,7)-1]} ${d.slice(0,4)}`,month=d=>new Date(d+"T00:00Z").toLocaleDateString("en-GB",{month:"long",year:"numeric",timeZone:"UTC"});
const size=v=>abs(v).toLocaleString("en-US",{minimumFractionDigits:1,maximumFractionDigits:1}),moved=v=>+abs(v).toFixed(1)?`${v>0?"rose":"fell"} ${size(v)}%`:"hardly moved";
const span=(a,b)=>b==last?"since "+day(dates[a]):`from ${day(dates[a])} to ${day(dates[b])}`;
// What each currency added between two days, unscaled, with the group it was in. Weights only change at a review, so each stretch between reviews needs two rates.
const added=(a,b)=>steps.flatMap((s,k)=>{const first=max(a,before(dates,s.from)-(dates.includes(s.from)?1:0)),next=steps[k+1],end=next?min(b,before(dates,next.from)-(dates.includes(next.from)?1:0)):b;
return first<end?Object.entries(s.w).map(([c,w])=>({c,g:s.g[c],v:w*log(level(c)[end]/level(c)[first])})):[]});
function words(change,share,a,b){const over=span(a,b),now=b==last,n=+abs(change).toFixed(1),up=change>0,did=up?"rose":"fell",part=Math.round(up?share:100-share),of=`against <b>${part}% of the basket</b>.`,days=(Date.parse(dates[b])-Date.parse(dates[a]))/864e5;
if(n<(days<=7?.3:.5))return[`The dollar ${now?"is":"was"} little changed ${over}`,`${n?`It ${now?"is":"was"} <b>${up?"up":"down"} ${n.toFixed(1)}%</b>`:`It ${now?"has ":""}moved <b>less than 0.1%</b>`}, and ${did} ${of}`];
const head=`The dollar ${now?`is ${up?"up":"down"}`:did} ${n.toFixed(1)}% ${over}`;
return part>=67?[head,`The move ${now?"is":"was"} <b>broad</b>: it ${did} ${of}`]:part>=50?[head,`The move ${now?"is":"was"} <b>uneven</b>: it ${did} ${of}`]:[head+", driven by a few currencies",`It ${did} against only <b>${part}% of the basket</b>.`]}
// Everything the page shows for the period from day `a` to day `b`, both places in `dates`.
function period(a,b){const ours=series("dollar"),change=pct(ours,a,b),parts=added(a,b),whole=sum(parts.map(p=>p.v)),k=abs(whole)>1e-9?100*(exp(whole/100)-1)/whole:1,by={};for(const p of parts)by[p.c]=(by[p.c]||0)+p.v*k;
const points=f=>sum(parts.filter(f).map(p=>p.v))*k,held=steps.findLast(s=>s.from<=dates[b]).w,rated=Object.keys(held).filter(c=>level(c)[a]!=null),up=rated.map(c=>held[c]*(level(c)[b]>level(c)[a]?1:level(c)[b]==level(c)[a]?.5:0)),breadth=100*sum(up)/sum(rated.map(c=>held[c]));
const F=series("fed_broad"),fed=dates.map((_,i)=>i).filter(i=>F[i]!=null),upto=(list,i)=>list.findLast(j=>j<=i),weekly=Date.parse(dates[b])-Date.parse(dates[a])>731*864e5;
let shown=X.moments.map((m,j)=>[j,dates.indexOf(m.date)]).filter(([,i])=>i>a&&i<=b),at=[];if(weekly){for(let i=b;i>a;i-=5)at.push(i);at=[...new Set([a,...at,...shown.map(m=>m[1])])].sort((x,y)=>x-y)}else for(let i=a;i<=b;i++)at.push(i);
const both=(list,make)=>{const x=upto(list,a),y=upto(list,b);return x!=null&&x<y?{from:day(dates[x]),to:day(dates[y]),short:b>list.at(-1),gap:x<a||y<b,...make(x,y)}:null},FP=["advanced","emerging"].map(p=>series("fed_"+p)),order=Object.entries(by).sort((x,y)=>abs(y[1])-abs(x[1])),rest=order.slice(8),[head,below]=words(change,breadth,a,b);
const steady=n=>{const v=series(n);for(let i=a;i<=b;i++)if(v[i]==null)return null;return pct(v,a,b)},was=X.periods.All;
return{own:true,a,b,holiday:b<=(fed.at(-1)??-1)&&F[b]==null,weekly,by,head,below,size:"",from:day(dates[a]),span:span(a,b),change,breadth:Math.round(breadth),exact:breadth,regrouped:dates[a]<steps.at(-1).from,unrated:Object.keys(held).filter(c=>level(c)[a]==null).map(name),
bars:{rows:[...order.slice(0,8).map(([c,v])=>[name(c),r2(v)]),...(rest.length?[[rest.length+" others",r2(sum(rest.map(r=>r[1])))]]:[])],total:r2(change)},
line:{dates:at.map(i=>dates[i]),ours:at.map(i=>r2(pct(ours,a,i))),fed:at.map(i=>{const x=upto(fed,a);return x==null||i>fed.at(-1)?null:r2(pct(F,x,upto(fed,i)))})},at,moments:shown.map(m=>m[0]),
compare:both(fed,(x,y)=>({ours:pct(ours,x,y),fed:pct(F,x,y),flows:pct(series("dollar_capital_flows"),x,y)})),
economies:was.economies.map(e=>({...e,change:pct(series("dollar_"+e.name),a,b),points:points(p=>X.advanced.includes(p.c)==(e.name=="advanced"))})),
beside:both(dates.map((_,i)=>i).filter(i=>FP.every(v=>v[i]!=null)),(x,y)=>({ours:["advanced","emerging"].map(p=>pct(series("dollar_"+p),x,y)),fed:FP.map(v=>pct(v,x,y))})),
groups:was.groups.map(g=>({...g,change:g.name=="neither"?null:steady("dollar_"+g.name.replace(" or unclassified","").replace(/[- ]/g,"_")),points:points(p=>p.g==g.name)}))}}
// The dollar against one currency over that period, in the form page.py gives for the set periods.
function currency(c,P){const{a,b}=P,v=level(c),the=X.currencies[c].the,joined=steps.find(s=>c in s.w).from,ours=series("dollar"),start=v.findIndex((x,i)=>i>=a&&x!=null);
if(start<0||start>=b)return{none:true,head:`We have no rate for ${the} for these dates`,below:start<0?"":`Our rate for it begins on ${day(dates[start])}.`,span:P.span,line:[],dates:[],index:[]};
const late=start>a,change=pct(v,start,b),now=b==last,over=late?(now?`since ${day(dates[start])}, when our rate for it begins`:`from ${day(dates[start])}, when our rate for it begins, to ${day(dates[b])}`):P.span,n=+abs(change).toFixed(1),added=P.by[c]||0;
let head=n?`The dollar ${now?`is ${change>0?"up":"down"}`:change>0?"rose":"fell"} ${size(change)}% against ${the} ${over}`:`The dollar ${now?"has ":""}hardly moved against ${the} ${over}`,below;
const whole=`the index, which ${moved(P.change)}${late?` over all the dates you picked`:""}`,It="T"+the.slice(1);
if(joined>dates[b])below=`${It} was not in the index then. It joined in ${month(joined)}.`;
else{if(+abs(added).toFixed(2)){const rank=Object.values(P.by).filter(x=>abs(x)>abs(added)).length;below=`This ${added>0?"added":"took"} ${abs(added).toFixed(2)} percentage points ${added>0?"to":"from"} ${whole}.`+(rank<10?` That was the ${["","second-","third-","fourth-","fifth-","sixth-","seventh-","eighth-","ninth-","tenth-"][rank]}largest effect of any currency.`:"");
if(joined<=dates[a]&&n&&change*added<0)below+=" The two differ in direction because its weight changed along the way."}else below=`This made almost no difference to ${whole}.`;
if(joined>dates[a])below+=` ${It} joined the index in ${month(joined)}, so only moves since then count here.`}
const at=P.at.filter(i=>i>start);at.unshift(start);return{head,below,span:late?span(start,b):P.span,change,dates:at.map(i=>dates[i]),line:at.map(i=>r2(pct(v,start,i))),index:at.map(i=>r2(pct(ours,start,i)))}}
// The two days used for a visitor's two dates: the last with rates on or before each. Says what is wrong if they cannot be used.
function find(from,to){const ok=d=>/^\d{4}-\d\d-\d\d$/.test(d)&&!isNaN(Date.parse(d));if(!ok(from)||!ok(to))return{wrong:"Pick both dates."};
if(from<dates[0])return{wrong:`The index starts on ${day(dates[0])}. Pick that day or a later one.`};if(to>X.date||from>X.date)return{wrong:`The latest figures are for ${day(X.date)}. Pick that day or an earlier one.`};if(from>=to)return{wrong:"The first date must be before the second."};
const a=before(dates,from),b=before(dates,to);if(a==b)return{wrong:"There were no new rates between those dates. Pick two that are further apart."};
const note=[[from,a],[to,b]].filter(([d,i])=>d!=dates[i]).map(([d,i])=>`There are no rates for ${day(d)}, so we used ${day(dates[i])}.`).join(" ");return{a,b,from:dates[a],to:dates[b],note}}
return{dates,find,period,currency}}
