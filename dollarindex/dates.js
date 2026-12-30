// The figures and sentences for any two dates, from the published files. Rules: docs/index-spec.md, "A visitor's own dates".
// It needs date-rules.js, and gives the browser the same things page.py works out for the set periods, and tests/test_dates.py compares the two.
// X is the page's own data. `files` holds the text of series.csv, currencies.csv and weights.csv.
function ownDates(X,files){
const parse=t=>{const[h,...r]=t.trim().split(/\r?\n/).map(l=>l.split(","));return{h,r}},{abs,log,exp,min,max}=Math;
const S=parse(files.series),C=parse(files.currencies),last=S.r.findIndex(r=>r[0]==X.date);
if(last<1||S.r.some((r,i)=>i<=last&&r[0]!=C.r[i]?.[0]))throw Error("the files do not match the page");
const dates=S.r.slice(0,last+1).map(r=>r[0]),column=(T,n)=>{const j=T.h.indexOf(n);return dates.map((_,i)=>j<0||!T.r[i][j]?null:+T.r[i][j])},seen={},level=c=>seen[c]??=column(C,c),series=n=>seen["index "+n]??=column(S,n);
const W=parse(files.weights),at=Object.fromEntries(W.h.map((n,j)=>[n,j])),steps=[];
for(const r of W.r)if(r[at.series]=="dollar"&&r[at.effective]<=X.date){let s=steps.find(s=>s.from==r[at.effective]);if(!s)steps.push(s={from:r[at.effective],w:{},g:{}});s.w[r[at.currency]]=+r[at.weight_percent];s.g[r[at.currency]]=r[at.group]}
steps.sort((a,b)=>a.from<b.from?-1:1);
const name=c=>X.currencies[c]?.name??X.left[c],{before,pct,sum,r2,day,span,words,breadth:share,points:drawn,find}=dateRules(dates);
const month=d=>new Date(d+"T00:00Z").toLocaleDateString("en-GB",{month:"long",year:"numeric",timeZone:"UTC"});
const size=v=>abs(v).toLocaleString("en-US",{minimumFractionDigits:1,maximumFractionDigits:1}),moved=v=>+abs(v).toFixed(1)?`${v>0?"rose":"fell"} ${size(v)}%`:"hardly moved";
// What each currency added between two days, unscaled, with the group it was in. Weights only change at a review, so each stretch between reviews needs two rates.
const added=(a,b)=>steps.flatMap((s,k)=>{const first=max(a,before(dates,s.from)-(dates.includes(s.from)?1:0)),next=steps[k+1],end=next?min(b,before(dates,next.from)-(dates.includes(next.from)?1:0)):b;
return first<end?Object.entries(s.w).map(([c,w])=>({c,g:s.g[c],v:w*log(level(c)[end]/level(c)[first])})):[]});
// Everything the page shows for the period from day `a` to day `b`, both places in `dates`.
function period(a,b){const ours=series("dollar"),change=pct(ours,a,b),parts=added(a,b),whole=sum(parts.map(p=>p.v)),k=abs(whole)>1e-9?100*(exp(whole/100)-1)/whole:1,by={};for(const p of parts)by[p.c]=(by[p.c]||0)+p.v*k;
const points=f=>sum(parts.filter(f).map(p=>p.v))*k,held=steps.findLast(s=>s.from<=dates[b]).w,breadth=share(held,c=>[level(c)[a],level(c)[b]]);
const F=series("fed_broad"),fed=dates.map((_,i)=>i).filter(i=>F[i]!=null),upto=(list,i)=>list.findLast(j=>j<=i);
const shown=X.moments.map((m,j)=>[j,dates.indexOf(m.date)]).filter(([,i])=>i>a&&i<=b),{weekly,at}=drawn(a,b,shown.map(m=>m[1]));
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
const It="T"+the.slice(1),held=steps.findLast(s=>s.from<=dates[b]).w,index=pct(ours,start,b);
// Why the index moved by a different amount. The same rules as beside_index in page.py.
const mine=n*Math.sign(change),all=+abs(index).toFixed(1)*Math.sign(index);
let why=`${late?"Over the same dates, the":"The"} index ${mine*all>0&&mine!=all?`${all>0?"rose":"fell"} ${abs(all)>n?"more":"less"}, ${size(index)}%`:moved(index)}${mine==all?all?" too.":" either.":", because it averages the dollar's moves against all its currencies."}`;
if(joined>dates[b])below=`${why} ${It} was not in the index then. It joined in ${month(joined)}.`;
else{const others=Object.keys(held).filter(o=>o!=c),rated=others.filter(o=>level(o)[start]!=null).map(o=>pct(level(o),start,b)),better=rated.filter(x=>x>change).length,worse=rated.filter(x=>x<change).length,most=max(better,worse);
why+=` ${It} did ${better>=worse?"better":"worse"} than ${most==rated.length?"all ":most+" of "}${rated.length==others.length?`the other ${rated.length}`:`the ${rated.length} others we have rates for`}. It ${now?"is":"was"} ${held[c].toFixed(1)}% of the index ${now?"now":"then"}, and its move `;
if(+abs(added).toFixed(2)){const rank=Object.values(P.by).filter(x=>abs(x)>abs(added)).length;below=`${why}${added>0?"added":"took"} ${abs(added).toFixed(2)} percentage points${added>0?"":" away"}.`+(rank<10?` That was the ${["","second-","third-","fourth-","fifth-","sixth-","seventh-","eighth-","ninth-","tenth-"][rank]}largest effect of any currency.`:"");
if(joined<=dates[a]&&n&&change*added<0)below+=" Its effect went the other way from the dollar's move because its weight changed along the way."}else below=why+"made almost no difference to it.";
if(joined>dates[a])below+=` ${It} joined the index in ${month(joined)}, so only moves since then count here.`}
const at=P.at.filter(i=>i>start);at.unshift(start);return{head,below,span:late?span(start,b):P.span,change,dates:at.map(i=>dates[i]),line:at.map(i=>r2(pct(v,start,i))),index:at.map(i=>r2(pct(ours,start,i)))}}
return{dates,find,period,currency}}
