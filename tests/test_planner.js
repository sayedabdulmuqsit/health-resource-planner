// Run:  node test_planner.js [planner.html]
const fs=require('fs');const file=process.argv[2]||__dirname+'/../docs/planner.html';const js=fs.readFileSync(file,'utf8').split('<script>')[1].split('</script>')[0];
const mod={};new Function('module','document',js)(mod,undefined);const C=mod.exports;
let fail=0;const ok=(n,c)=>{console.log((c?'PASS':'FAIL')+'  '+n);if(!c)fail++};const near=(a,b,t)=>Math.abs(a-b)<=t;
// CSV and dates
const r=C.parseCSV('\uFEFFa,b\r\n"x, y",2\r\n"say ""hi""",3\r\n');
ok('CSV: quotes, commas, CRLF and BOM',r.length===3&&r[0][0]==='a'&&r[1][0]==='x, y'&&r[2][0]==='say "hi"');
ok('dates: ISO and day-first',C.pdate('2026-12-31')===Date.UTC(2026,11,31)&&C.pdate('31/12/2026')===Date.UTC(2026,11,31));
ok('dates: impossible dates rejected',isNaN(C.pdate('2026-02-30'))&&isNaN(C.pdate('hello')));
// series: 14 weeks of daily data -> weekly
const D0=Date.UTC(2025,0,6),rows=[];for(let i=0;i<98;i++)rows.push([new Date(D0+i*864e5).toISOString().slice(0,10),'100','80']);
const S=C.series(rows,{date:0,occ:2,avail:1});
ok('series: daily rows grouped into 14 weeks',S.unit==='week'&&S.t.length===14&&near(S.y[0],0.8,1e-9));
ok('series: bad rows reported',C.series(rows.concat([['nope','1','1']]),{date:0,occ:2,avail:1}).bad.length===1);
ok('series: too little data gives a clear message',!!C.series(rows.slice(0,5),{date:0,occ:2,avail:1}).err);
const gap=rows.filter((_,i)=>i<28||i>=35);ok('series: a missing week is filled',C.series(gap,{date:0,occ:2,avail:1}).filled===1);
// forecasting: seasonal weekly series, 3 years
const y=[];for(let t=0;t<156;t++)y.push(0.78+0.0003*t+0.06*Math.cos(2*Math.PI*(t-2)/52));
const F=C.best(y.slice(0,144),52,12);const truth=y.slice(144);
ok('forecast: seasonal series picks a seasonal method',/Seasonal|Same period/.test(F.name));
ok('forecast: beats repeating the last value',F.mae<F.naive);
ok('forecast: next 12 weeks within 1.5 points of the truth',F.fc.every((v,i)=>near(v,truth[i],0.015)));
ok('forecast: flat series gives flat forecast',(()=>{const f=C.best(Array(40).fill(0.8),12,6);return f.fc.every(v=>near(v,0.8,0.01))})());
ok('forecast: too short a series is refused',!!C.best([1,2,3],12,6).err);
ok('ML: gradient-boosting model is tested alongside the statistical methods',F.all.some(c=>/gradient/.test(c.name)));
ok('ML: it beats repeating the last value on seasonal data',F.all.find(c=>/gradient/.test(c.name)).mae<F.naive);
const GM=C.gbFit(y.slice(0,144),52);ok('ML: its own 12-week forecast is within 3 points of the truth',GM&&C.gbFc(GM,12).every((v,i)=>near(v,truth[i],0.03)));
ok('ML: refuses to train on too little data',C.gbFit(y.slice(0,30),52)===null);
// capacity and what-if
const cap={cur:.9,yearMean:.8,peak:.95,over:.1,occ:300,av:400},w=C.whatif(cap,0.1,45,5.5);
ok('what-if: 10% shorter stays on 300 occupied beds frees 30 beds',near(w.freed,30,1e-9)&&near(w.days,10950,1e-6));
ok('what-if: occupancy, carbon and waste',near(w.occ2,0.675,1e-9)&&near(w.co2,492.75,1e-6)&&near(w.waste,60.225,1e-6));
// supplies, hand-checked
const A=Date.UTC(2026,0,1),dd=n=>new Date(A+n*864e5).toISOString().slice(0,10),m={item:0,on:1,use:2,exp:3,lead:4,cost:5},o={safety:3,maxCover:60};
const P=C.supply([['Expiring',100,10,dd(5),7,2],['Short',20,10,dd(300),7,1],['Over',1000,10,dd(400),7,1],['Fine',300,10,dd(200),7,1],['Expired',50,5,dd(-3),7,4],['NoUse',10,0,dd(100),7,1]],m,A,o).items;
const g=n=>P.find(x=>x.name===n);
ok('supply: 100 units, use 10/day, expires in 5 days -> 50 expire, value 100',g('Expiring').expU===50&&g('Expiring').expV===100&&g('Expiring').flags.includes('Expiring'));
ok('supply: 20 units at 10/day with 7-day lead -> reorder 80',g('Short').flags.includes('Reorder now')&&g('Short').ord===80);
ok('supply: 1000 units at 10/day -> 400 excess beyond 60 days',g('Over').excU===400&&g('Over').status==='Overstocked'&&g('Over').ord===0);
ok('supply: healthy item is OK with no order',g('Fine').status==='OK'&&g('Fine').ord===0);
ok('supply: already expired stock is all expiring',g('Expired').expU===50);
ok('supply: item with no use does not divide by zero',g('NoUse').cover===Infinity&&g('NoUse').expU===0);
ok('supply: bad rows are reported, not guessed',C.supply([['x','abc',1,dd(5)]],m,A,o).bad.length===1);
// sample data, end to end
const s=C.sample(Date.UTC(2026,10,28)),ar=C.parseCSV(s.activity),ir=C.parseCSV(s.inventory);
ok('sample: 3 years of daily beds and 40 stock rows',ar.length===1096&&ir.length===41);
const SS=C.series(ar.slice(1),{date:0,avail:1,occ:2});ok('sample: weekly series of about 156 weeks',SS.t.length>=155&&SS.t.length<=157&&!SS.bad.length);
const FF=C.best(SS.y,52,12);ok('sample: model chosen and beats the naive baseline',FF.mae<FF.naive&&FF.fc.length===12);
const SP=C.supply(ir.slice(1),{item:0,on:2,use:3,exp:4,lead:5,cost:6,site:7},Date.UTC(2026,10,28),o);ok('sample: all 40 rows read, some flagged',SP.items.length===40&&!SP.bad.length&&SP.items.some(x=>x.status!=='OK'));
// new features
const q=[];for(let i=0;i<40;i++)q.push([new Date(Date.UTC(2016,i*3,1)).toISOString().slice(0,10),'1000',String(Math.round(820+40*Math.cos(2*Math.PI*i/4)+i))]);
const SQ=C.series(q,{date:0,avail:1,occ:2});ok('quarterly: 40 quarters read with a cycle of 4',SQ.unit==='quarter'&&SQ.p===4&&SQ.t.length===40);
const FQ=C.best(SQ.y,SQ.p,4);ok('quarterly: forecast beats repeating the last value',FQ.mae<FQ.naive&&FQ.fc.length===4);
const fakeS={t:[Date.UTC(2026,0,5)],unit:'week'},fakeF={fc:[.78,.79,.80,.81],sd:0.01};
ok('surge: +0% stays under 85% but +10% crosses it',C.crossing(fakeS,fakeF,.85,1).sure===null&&C.crossing(fakeS,fakeF,.85,1.1).sure===Date.UTC(2026,0,5)+7*864e5);
ok('trust: strong, modest, weak and short tests are labelled',C.trust({mae:.01,naive:.05,ho:12,name:'x'}).level==='green'&&C.trust({mae:.04,naive:.05,ho:12,name:'x'}).level==='amber'&&C.trust({mae:.05,naive:.05,ho:12,name:'Repeat the last value'}).level==='red'&&C.trust({mae:.01,naive:.05,ho:3,name:'x'}).level==='amber');
const LS=C.longstay([['2026-01-01','5','10','20'],['2026-01-03','6','12','25'],['2026-01-02','7','14','30']],{date:0,l7:1,l14:2,l21:3});ok('long stay: takes the latest dated row',LS.l21===25&&LS.l7===6);
const TI=C.supply([['Gauze','A',300,10,dd(10),7,2,'Ward A'],['Gauze','B',10,10,dd(100),7,2,'Ward B'],['Mask','A',50,10,dd(10),7,1,'Ward A']],{item:0,site:1,on:2,use:3,exp:4,lead:5,cost:6},A,o).items;
const TR=C.transfers(TI,3);ok('transfers: expiring gauze at Ward A goes to Ward B (up to what B can use)',TR.length===1&&TR[0].from==='A'&&TR[0].to==='B'&&TR[0].qty===90);
// page behaviour with a fake document
const els={};const el=id=>els[id]||(els[id]={innerHTML:'',textContent:'',value:'',onclick:null,onchange:null,oninput:null});
el('thr').value='85';el('sf').value='3';el('mc').value='60';el('cc').value='45';el('cw').value='5.5';
const doc={getElementById:el,createElement:()=>({click(){}})};new Function('module','document',js)({},doc);
ok('page: starts with a prompt to load data',el('res').innerHTML.includes('Load a bed file'));
el('demo').onclick();
ok('page: sample data shows a chart, a supply table and actions',el('res').innerHTML.includes('<svg')&&el('res').innerHTML.includes('<table')&&el('res').innerHTML.includes('Do this first'));
ok('page: reports rows read and no errors',el('chk').innerHTML.includes('rows read')&&!el('chk').innerHTML.includes('bad'));
const before=el('res').innerHTML;el('lo').oninput({});
ok('page: weekly brief, reliability badge and surge slider are shown',el('res').innerHTML.includes('id="brief"')&&el('res').innerHTML.includes('Forecast reliability')&&el('res').innerHTML.includes('id="sg"'));
const b2=el('res').innerHTML;el('sg').oninput({target:{value:'30'}});ok('page: surge slider updates without redrawing',el('res').innerHTML===b2&&el('so').innerHTML.includes('Peak forecast occupancy'));
el('ld').oninput({});ok('page: long-stay slider sizes the beds freed',el('dl2').innerHTML.includes('beds'));
ok('page: ward transfers are listed',el('res').innerHTML.includes('Move stock between wards'));
ok('page: shorter-stay slider updates the estimate without redrawing the page',el('res').innerHTML===before&&el('wi').innerHTML.includes('beds'));
el('a_occ').onchange({target:{value:'-1'}});ok('page: unmapped column gives a clear message',el('chk').innerHTML.includes('choose the date'));
// real NHS beds demo
el('demor').onclick();
ok('page: real NHS beds button loads 14 quarters, chart and forecast',el('chk').innerHTML.includes('rows read')&&el('res').innerHTML.includes('<svg')&&el('res').innerHTML.includes('Forecast reliability'));
ok('page: real NHS beds still show the simulated stock table',el('res').innerHTML.includes('<table'));
el('nhs').value='bar';el('demor').onclick();ok('page: Barts trust data also loads',el('res').innerHTML.includes('<svg'));
process.exit(fail?1:0);