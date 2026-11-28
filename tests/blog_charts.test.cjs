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
