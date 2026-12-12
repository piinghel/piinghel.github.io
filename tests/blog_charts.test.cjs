const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const charts=require('../assets/js/blog-charts.js');
const vm=require('node:vm');
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/low-volatility-sizing/performance.json')));
const returns=id=>data.series.find(s=>s.id===id).values.map(v=>v/data.scale);
const episodes=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/low-volatility-sizing/episodes.json')));
const episodeReturns=id=>episodes.series.find(s=>s.id===id).values.map(v=>v/episodes.scale);

test('calibrated Ridge reuses the same daily P&L in both attribution articles',()=>{
  const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/portfolio-attribution/calibrated',name+'.json')));
  const styles=read('styles'),legs=read('legs'),performance=read('performance');
  const rows=new Map([...styles.series,...legs.series].map(series=>[series.id,series.values]));
  const groups=styles.charts.themes.series;
  const {declines,rallies,spikes,base}=styles.charts.regimes.masks;
  const net=performance.series.find(series=>series.id==='net').values;
  assert.deepEqual(legs.dates,styles.dates);
  assert.deepEqual(performance.dates.slice(1),styles.dates);
  for(const [i] of styles.dates.entries()){
    for(const [book,gross] of [['total','gross'],['long','long_gross'],['short','short_gross']]){
      const sum=groups.reduce((total,group)=>total+rows.get(book+'_'+group)[i],0);
      assert.ok(Math.abs(sum-rows.get(gross)[i])<=groups.length);
    }
    assert.ok(Math.abs(net[i+1]-rows.get('total_book')[i])<=1);
    assert.equal(declines[i]+rallies[i]+spikes[i]+base[i],1);
  }
  const history=read('style-history').charts['family-history'];
  assert.deepEqual(history.dateBounds,[styles.dates[0],styles.dates.at(-1)]);
  assert.deepEqual(history.components.low_risk,['market','beta','residual_volatility']);
  assert.ok(styles.charts.themes.replaceExpandedComponents);
  assert.deepEqual(history.books.total.values.exp,{});
  for(const side of ['long','short']){
    const subtotal=legs.series.find(series=>series.id===side+'_low_risk');
    assert.equal(subtotal.label,'Market + risk styles');
    const size=history.books[side].values.exp.size.filter(value=>value!==null);
    assert.ok(size.reduce((a,b)=>a+b,0)/size.length<0);
  }
});

test('Ridge fit intervals are centered on each plotted leg and trading window',()=>{
  const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/portfolio-attribution/calibrated',name+'.json')));
  const styles=read('styles'),legs=read('legs');
  const rows=new Map([...styles.series,...legs.series].map(series=>[series.id,series.values]));
  const {intervals,fitIntervals,episodes}=styles.charts.themes;
  const later=styles.dates.find(day=>day>=episodes[1][1]);
  assert.ok(later>episodes[1][1]);
  assert.ok(intervals[later+'/'+styles.dates.at(-1)]);
  assert.deepEqual(Object.keys(fitIntervals),Object.keys(intervals));
  for(const [window,sides] of Object.entries(fitIntervals)){
    const [first,last]=window.split('/').map(day=>styles.dates.indexOf(day));
    for(const [side,groups] of Object.entries(sides)){
      const gross=rows.get(side==='total'?'gross':side+'_gross').slice(first,last+1);
      const mean=gross.reduce((a,b)=>a+b,0)/gross.length;
      const demeaned=gross.map(value=>value-mean);
      const squares=demeaned.reduce((a,b)=>a+b*b,0);
      for(const [key,[[pnlLow,pnlHigh],[riskLow,riskHigh]]] of Object.entries(groups)){
        const values=rows.get(side+'_'+key).slice(first,last+1);
        const pnl=values.reduce((a,b)=>a+b,0)/values.length/styles.scale*styles.annualization*100;
        const risk=values.reduce((a,b,i)=>a+b*demeaned[i],0)/squares*100;
        assert.ok(pnlLow<=pnlHigh && riskLow<=riskHigh);
        assert.ok(Math.abs((pnlLow+pnlHigh)/2-pnl)<.00001);
        assert.ok(Math.abs((riskLow+riskHigh)/2-risk)<.00001);
      }
    }
  }
});

test('the risk chart keeps monthly volatility levels and the 7% budget after 2021',()=>{
  const file=path.join(__dirname,'../assets/factor-risk-sizing/realized-risk.json');
  const {charts:specs,dates,series,scale}=JSON.parse(fs.readFileSync(file));
  const risk=specs['realized-risk'];
  assert.equal(risk.kind,'values');
  const periods=charts.displayPeriods(risk.episodes,dates,false);
  const [label,start,end]=periods.at(-1);
  assert.equal(label,'2022–May 2026');
  const first=dates.findIndex(date=>date>=start);
  assert.equal(dates[first],'2022-01-31');
  assert.equal(end,dates.at(-1));
  assert.equal(end,'2026-05-27');
  const levels=id=>series.find(row=>row.id===id).values.slice(first).map(value=>value/scale);
  assert.deepEqual(levels('budget'),Array(53).fill(7));
  assert.equal(Math.min(...levels('shrinkage')).toFixed(1),'8.9');
});

test('one-dollar growth rebases at each opening close with readable ticks on short windows',()=>{
  const returns=[0,.1,-.2,.05];
  for(const first of [0,1,2]) {
    const dollar=charts.path(returns,first,3,1),index=charts.path(returns,first,3);
    assert.equal(dollar.equity[0],1);
    dollar.equity.forEach((wealth,i)=>assert.ok(Math.abs(wealth*100-index.equity[i])<1e-10));
    dollar.drawdown.forEach((loss,i)=>assert.ok(Math.abs(loss-index.drawdown[i])<1e-12));
  }
  assert.deepEqual(charts.narrowGrowthTicks(.96,1.34),[.9,1,1.1,1.2,1.3,1.4]);
  assert.equal(charts.narrowGrowthTicks(1,16),null);
});

test('period buttons retain event names and include the first return after a holiday',()=>{
  const dates=['2021-12-30','2021-12-31','2022-01-03','2022-01-04','2026-05-27'];
  const periods=[['Later period','2022-01-01','2026-05-27'],['Rebound','2021-12-31','2022-01-04']];
  assert.deepEqual(charts.displayPeriods(periods,dates,true),[
    ['2022–May 2026','2021-12-31','2026-05-27'],periods[1]
  ]);
  assert.deepEqual(charts.displayPeriods(periods,dates,false),[
    ['2022–May 2026','2022-01-01','2026-05-27'],periods[1]
  ]);
  assert.deepEqual(charts.displayPeriods(undefined,dates,false),[]);
});

test('deferred charts start once near the viewport and work without an observer',async()=>{
  for(const supported of [true,false]) {
    let notify,starts=0;
    const classes=new Set(),host={classList:{add:c=>classes.add(c),remove:c=>classes.delete(c)}};
    const document={readyState:'complete',querySelectorAll:()=>[]},window={document};
    if(supported)window.IntersectionObserver=class {
      constructor(callback){notify=callback;}observe(){}unobserve(){}
    };
    vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../assets/js/blog-charts.js'),'utf8'),{window,document});
    window.BlogCharts.whenVisible(host,()=>{starts++;});
    if(supported) {
      notify([{target:host,isIntersecting:false}]);assert.equal(starts,0);
      notify([{target:host,isIntersecting:true}]);notify([{target:host,isIntersecting:true}]);
    }
    await new Promise(resolve=>setImmediate(resolve));
    assert.equal(starts,1);assert.equal(classes.has('chart-pending'),false);
  }
});

test('fixed-notional P&L rebases additively, including its drawdown',()=>{
  assert.deepEqual(charts.additivePath([0,.1,-.2,.05],0,3),{equity:[0,10,-10,-5],drawdown:[0,0,-20,-15]});
  assert.deepEqual(charts.additivePath([0,.1,-.2,.05],1,3),{equity:[0,-20,-15],drawdown:[0,-20,-15]});
});

test('fixed-capital losses and underwater sessions follow the plotted risk scale',()=>{
  const bundle=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/equity-model-comparison/net-pnl.json')));
  assert.notEqual(bundle.charts.pnl.statistics,false);
  assert.equal(bundle.charts.pnl.matchVolatilityByDefault,true);
  const [,opening,close]=bundle.charts.pnl.episodes.find(([label])=>label==='1999–2021');
  const first=bundle.dates.indexOf(opening)+1;
  const last=bundle.dates.indexOf(close);
  const ridge=bundle.series.find(s=>s.id==='ridge').values.slice(first,last+1).map(v=>v/bundle.scale);
  const raw=charts.stats(ridge,bundle.annualization,true);
  const matched=charts.stats(ridge.map(r=>r*.07/raw.volatility),bundle.annualization,true);
  assert.equal(raw.drawdown.toFixed(4),'-0.1798');
  assert.equal(matched.drawdown.toFixed(4),'-0.1547');
  assert.equal(raw.underwater_sessions,686);
  assert.equal(matched.underwater_sessions,686);
  assert.ok(Math.abs(matched.volatility-.07)<1e-12);
  assert.ok(Math.abs(raw.sharpe-matched.sharpe)<1e-12);
});

test('an exact recovery ends a drawdown and an unfinished decline counts to the window end',()=>{
  assert.equal(charts.stats([.01,-.01,.001,.009,0,0],252,true).underwater_sessions,2);
  assert.equal(charts.stats(Array(12).fill(.0001)).sharpe,null);
  for(const additive of [false,true]) {
    const values=additive?[-.25,.25,-.125,0,-.125]:[-.5,1,-.125,0,-.125];
    assert.equal(charts.stats(values,252,additive).underwater_sessions,3);
    assert.equal(charts.stats([0,0],252,additive).underwater_sessions,0);
  }
});

test('predictor decile windows begin after the performance opening mark', () => {
  const read = name => JSON.parse(fs.readFileSync(path.join(__dirname, '../assets/combining-predictors', name)));
  const deciles = read('deciles.json');
  const performance = read('performance.json');
  const expected = performance.charts.performance.episodes.map(([label, opening, end]) => [
    label, deciles.dates.find(day => day > opening), end
  ]);
  assert.deepEqual(deciles.charts.deciles.episodes, expected);
});

test('calibrated regime bars agree with the article on both legs and the book',()=>{
  const directory=path.join(__dirname,'../assets/portfolio-attribution/calibrated');
  const read=name=>JSON.parse(fs.readFileSync(path.join(directory,name+'.json')));
  const styles=read('styles'),legs=read('legs');
  const rows=new Map([...styles.series,...legs.series].map(series=>[series.id,series.values]));
  const keys=['long_gross','short_gross','total_book','total_low_risk'];
  for(const [regime,sessions,expected] of [
    ['declines',1284,[-48.14,55.70,6.03,-2.50]],
    ['rallies',1419,[47.48,-38.00,8.07,2.41]]
  ]){
    const mask=styles.charts.regimes.masks[regime];
    assert.equal(mask.reduce((sum,value)=>sum+value,0),sessions);
    const annual=keys.map(key=>{
      const total=rows.get(key).reduce((sum,value,i)=>sum+value*mask[i],0);
      return Number((total/styles.scale/sessions*styles.annualization*100).toFixed(2));
    });
    assert.deepEqual(annual,expected);
  }
});

test('a selected window excludes the return into its opening close',()=>{
  const values=[0,.1,-.2,.05];
  assert.deepEqual(charts.path(values,1,3).equity,[100,80,84]);
  assert.ok(Math.abs(charts.path(values,1,3).drawdown[1]+.2)<1e-14);
  assert.equal(charts.stats([.1]),null);
  assert.equal(charts.stats([0,0]).sharpe,null);
});

test('the low-volatility portfolio outcomes survive export at published precision',()=>{
  for(const [id,expected] of [
    ['strategy',['6.8','9.8','0.72','-38.0']],
    ['equal',['-3.3','33.4','0.07','-87.8']],
    ['hedged',['8.0','24.5','0.44','-68.2']]]) {
    const s=charts.stats(returns(id).slice(1));
    assert.deepEqual([(s.annual_return*100).toFixed(1),(s.volatility*100).toFixed(1),s.sharpe.toFixed(2),(s.drawdown*100).toFixed(1)],expected);
  }
});

test('both rally book contributions reconcile to total growth',()=>{
  for(const [a,b,loss,market] of [['1998-10-08','2000-03-09',-38,52],['2025-04-03','2026-05-27',-12,39]]) {
    const first=episodes.dates.indexOf(a),last=episodes.dates.indexOf(b),gross=episodeReturns('gross');
    const equity=charts.path(gross,first,last).equity;
    const long=charts.linked(episodeReturns('long'),gross,first,last),short=charts.linked(episodeReturns('short'),gross,first,last);
    equity.forEach((v,i)=>assert.ok(Math.abs(v-100-long[i]-short[i])<1e-6));
    assert.equal(Math.round(equity.at(-1)-100),loss);
    assert.equal(Math.round(charts.path(episodeReturns('index'),first,last).equity.at(-1)-100),market);
  }
});

test('display sampling preserves full-window endpoints and extreme losses',()=>{
  const values=charts.path(returns('equal'),0,data.dates.length-1);
  const indices=charts.displayIndices(data.dates,[values.equity,values.drawdown]);
  assert.equal(indices[0],0);assert.equal(indices.at(-1),data.dates.length-1);
  assert.equal(Math.min(...indices.map(i=>values.drawdown[i])),Math.min(...values.drawdown));
  assert.ok(indices.length<data.dates.length);
});

test('calendar dots that share a lane stay at least a marker width apart',()=>{
  const data=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/rebalancing-luck/ridge-calendars.json')));
  const periods=data.charts.calendars.periods;
  for(const period of periods)for(const count of [1,2,3]) {
    const values=period.points.filter(point=>point.sleeves===count).map(point=>point.annual_return);
    for(const width of [174,205,290,450,560]){
      const spacing=(count===3?10:8)*(period.limits[1]-period.limits[0])/width;
      const lanes=charts.calendarLanes(values,spacing);
      assert.equal(lanes.length,values.length);
      for(const [i,lane] of lanes.entries()) {
        for(let j=0;j<i;j++)if(lanes[j]===lane)assert.ok(Math.abs(values[j]-values[i])>=spacing);
      }
    }
  }
  const singles=periods[1].points.filter(p=>p.sleeves===1).sort((a,b)=>a.annual_return-b.annual_return);
  assert.deepEqual([singles[0],singles.at(-1)].map(p=>[p.weekday,p.schedules,p.annual_return.toFixed(2)]),
    [[2,'2','5.65'],[2,'3','9.42']]);
  assert.equal(periods[1].points.find(p=>p.weekday===2&&p.sleeves===3).annual_return.toFixed(2),'7.58');
});

test('the last long candidate changes between 25% and 50% removal',()=>{
  const file=path.join(__dirname,'../assets/ridge-style-removal/removal-diagram.json');
  const {removal,stocks:[a,b]}=JSON.parse(fs.readFileSync(file)).charts.scores;
  assert.deepEqual(removal,[0,25,50,75,100]);
  assert.deepEqual(a.scores,removal.map(p=>80-p*40/100));
  assert.deepEqual(b.scores,removal.map(p=>60+p*20/100));
  assert.deepEqual(removal.map((_,i)=>a.scores[i]>b.scores[i]?a.name:b.name),['A','A','B','B','B']);
});

test('all 27 formation years preserve stock pairs, common dates and the reported contrasts',()=>{
  const data=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/residual-risk/correlations.json')));
  const {years,example,limit,colors}=data.charts.correlations;
  assert.equal(example,2021);
  assert.deepEqual(years.map(c=>c.year),Array.from({length:27},(_,i)=>1998+i));
  assert.equal(limit,.4);
  for(const stops of Object.values(colors))assert.equal(stops.length%2,1);
  for(const {year,edges,groups,panels} of years){
    assert.equal(edges[0],0);
    const stocks=edges.at(-1),sizes=edges.slice(1).map((end,i)=>end-edges[i]);
    assert.ok(sizes.every(size=>size>1&&size<=20));
    assert.equal(groups.length,10);
    const group=i=>groups.filter(start=>start<=i).length;
    const n=sizes.length;
    const [raw,formation,forward]=panels;
    assert.equal(raw.first,formation.first);
    assert.equal(raw.last,formation.last);
    assert.equal(Number(formation.last.slice(0,4)),year);
    assert.ok(formation.last<forward.first&&forward.first<forward.last);
    for(const panel of panels) {
      assert.equal(panel.triangle.length,n*(n+1)/2);
      const counts=[0,0],sums=[0,0];
      for(let row=0;row<n;row++)for(let col=0;col<n;col++) {
        const value=charts.stockTile(panel.triangle,col,row);
        assert.equal(value,charts.stockTile(panel.triangle,row,col));
        assert.ok(Number.isFinite(value)&&Math.abs(value)<=1);
        const pairs=sizes[row]*(sizes[col]-(row===col?1:0)),bucket=group(row)===group(col)?0:1;
        counts[bucket]+=pairs;sums[bucket]+=pairs*value;
      }
      assert.equal(counts[0]+counts[1],stocks*(stocks-1));
      assert.ok(Math.abs((sums[0]+sums[1])/(stocks*(stocks-1))-panel.mean)<1e-6);
      assert.ok(Math.abs(sums[0]/counts[0]-sums[1]/counts[1]-panel.gap)<1e-6);
    }
    if(year===example) {
      assert.equal(stocks,850);
      assert.equal(Math.round(raw.mean*1000),247);
      assert.ok(Math.abs(formation.gap-.084528424)<1e-6);
      assert.ok(Math.abs(forward.gap-.050488797)<1e-6);
    }
    if(year===2020)assert.deepEqual([formation,forward].map(p=>Math.round(p.gap*1000)),[91,29]);
  }
  assert.equal(years.reduce((a,b)=>a.panels[2].gap>b.panels[2].gap?a:b).year,example);
});

test('the twelve expanding windows use the saved fit dates and keep the reporting split inside one forecast block',()=>{
  const directory=path.join(__dirname,'../assets/combining-predictors');
  const {windows,split,start}=JSON.parse(fs.readFileSync(path.join(directory,'refits.json'))).charts.refits;
  const dates=fs.readFileSync(path.join(directory,'evidence/results/chosen_penalty_by_refit.csv'),'utf8').trim().split(/\r?\n/).slice(1);
  assert.equal(start,'1995-01-12');
  assert.equal(windows.length,12);
  assert.deepEqual(windows.map(([end,from])=>[from,end]),dates.map(line=>line.split(',').slice(0,2)));
  for(const [i,[end,from,to]] of windows.entries()){
    assert.ok(start<end&&end<from&&from<to);
    if(i)assert.equal(Date.parse(from)-Date.parse(windows[i-1][2]),86400000);
  }
  assert.equal(windows.at(-1)[2],'2026-05-27');
  assert.deepEqual(windows.find(([,from,to])=>from<=split&&to>=split),['2020-01-17','2020-02-20','2022-07-07']);
});
