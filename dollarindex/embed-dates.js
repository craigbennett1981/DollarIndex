// The chart for other websites, for any two dates. It uses the page's own rules in date-rules.js.
// B is site/embed/days.json; `first` and `end` are the currencies' levels on the two days, from site/embed/<year>.csv.
function smallDates(B){const R=dateRules(B.dates);return{find:R.find,latest:B.dates.at(-1),period(a,b,first,end){
const held=B.weights.findLast(([from])=>from<=B.dates[b])[1],[head,below]=R.words(R.pct(B.levels,a,b),R.breadth(held,c=>[first[c],end[c]]),a,b);
const{weekly,at}=R.points(a,b,B.marked.filter(i=>i>a&&i<=b));
return{own:true,head,below:below.replace(/<\/?b>/g,""),span:R.span(a,b),weekly,dates:at.map(i=>B.dates[i]),ours:at.map(i=>R.r2(R.pct(B.levels,a,i)))}}}}
// One day's row of a year's file: {currency: level}.
function dayRow(text,date){const[head,...rows]=text.trim().split(/\r?\n/).map(l=>l.split(",")),r=rows.find(r=>r[0]==date);if(!r)throw Error("no figures for "+date);return Object.fromEntries(head.map((c,j)=>[c,j&&r[j]?+r[j]:null]))}
