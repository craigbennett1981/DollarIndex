// What the page (dates.js) and the chart for other websites (embed-dates.js) share for any two dates, so both give the same answer.
// `dates` is every day with figures, first to last. Rules: docs/index-spec.md, "A visitor's own dates".
function dateRules(dates){
const last=dates.length-1,{abs,max}=Math,sum=a=>a.reduce((s,v)=>s+v,0),r2=v=>+v.toFixed(2)+0,before=(a,d)=>{let i=a.length-1;while(i>=0&&a[i]>d)i--;return i},pct=(v,a,b)=>100*(v[b]/v[a]-1);
const M="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "),day=d=>`${+d.slice(8)} ${M[+d.slice(5,7)-1]} ${d.slice(0,4)}`;
const span=(a,b)=>b==last?"since "+day(dates[a]):`from ${day(dates[a])} to ${day(dates[b])}`,days=(a,b)=>(Date.parse(dates[b])-Date.parse(dates[a]))/864e5;
function words(change,share,a,b){const over=span(a,b),now=b==last,n=+abs(change).toFixed(1),up=change>0,did=up?"rose":"fell",part=Math.round(up?share:100-share),of=`against <b>${part}% of the basket</b>.`;
if(n<(days(a,b)<=7?.3:.5))return[`The dollar ${now?"is":"was"} little changed ${over}`,`${n?`It ${now?"is":"was"} <b>${up?"up":"down"} ${n.toFixed(1)}%</b>`:`It ${now?"has ":""}moved <b>less than 0.1%</b>`}, and ${did} ${of}`];
const head=`The dollar ${now?`is ${up?"up":"down"}`:did} ${n.toFixed(1)}% ${over}`;
return part>=67?[head,`The move ${now?"is":"was"} <b>broad</b>: it ${did} ${of}`]:part>=50?[head,`The move ${now?"is":"was"} <b>uneven</b>: it ${did} ${of}`]:[head+", driven by a few currencies",`It ${did} against only <b>${part}% of the basket</b>.`]}
// The share of the basket the dollar rose against. `held` is {currency: weight}, and `levels` gives a currency's level at both ends.
function breadth(held,levels){const rated=Object.keys(held).filter(c=>levels(c)[0]!=null),up=rated.map(c=>{const[x,y]=levels(c);return held[c]*(y>x?1:y==x?.5:0)});return 100*sum(up)/sum(rated.map(c=>held[c]))}
// The days a line is drawn at: all of them, or over two years one a week back from the last, with the first and any `marked` ones.
function points(a,b,marked){const weekly=days(a,b)>731;let at=[];if(weekly){for(let i=b;i>a;i-=5)at.push(i);at=[...new Set([a,...at,...marked])].sort((x,y)=>x-y)}else for(let i=a;i<=b;i++)at.push(i);return{weekly,at}}
// The two days used for a visitor's two dates: the last with rates on or before each. Says what is wrong if they cannot be used.
function find(from,to){const ok=d=>/^\d{4}-\d\d-\d\d$/.test(d)&&!isNaN(Date.parse(d)),end=dates[last];if(!ok(from)||!ok(to))return{wrong:"Pick both dates."};
if(from<dates[0])return{wrong:`The index starts on ${day(dates[0])}. Pick that day or a later one.`};if(to>end||from>end)return{wrong:`The latest figures are for ${day(end)}. Pick that day or an earlier one.`};if(from>=to)return{wrong:"The first date must be before the second."};
const a=before(dates,from),b=before(dates,to);if(a==b)return{wrong:"There were no new rates between those dates. Pick two that are further apart."};
const note=[[from,a],[to,b]].filter(([d,i])=>d!=dates[i]).map(([d,i])=>`There are no rates for ${day(d)}, so we used ${day(dates[i])}.`).join(" ");return{a,b,from:dates[a],to:dates[b],note}}
return{before,pct,sum,r2,day,span,words,breadth,points,find}}
