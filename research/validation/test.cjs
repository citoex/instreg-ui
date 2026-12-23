'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {data,legacy,months,days,label,expand,train,evaluate,rank,procedure,islands,forward,report}=require('./model.cjs');
const get=id=>data.episodes.find(e=>e.id===id);
const approx=(x,y)=>assert.ok(Math.abs(x-y)<1e-12,[x,y].join(' != '));
test('Every cited record resolves. All rosters are complete and unique.',()=>{
  const roster=data.episodes.map(e=>expand(e).length);
  assert.deepEqual(roster,[11,11,10,10,14,4,11]);
  assert.equal(new Set(data.episodes.map(e=>e.id)).size,7);
  for(const record of [...Object.values(data.milestones), ...Object.values(data.forward),data.islands]) {
    for(const k of record.refs) assert.ok(data.sources[k][1].startsWith('https://'));
  }
  for(const [,url] of Object.values(data.sources)) assert.equal(new URL(url).protocol,'https:');
  assert.throws(()=>expand({...get('RCEP'),links:{pending:'JP'}}));
  assert.throws(()=>expand({...get('RCEP'),links:{pending:'KR KR'}}));
  assert.throws(()=>expand({...get('RCEP'),links:{'2020-01-01':'KR'}}));
});
test('Use calendar months and inclusive deadlines. Missing, immature and failed differ.',()=>{
  assert.equal(months('2020-02-29',12),'2021-02-28');
  const r={signed:'2021-01-01',applied:'2023-01-01'};
  assert.equal(label(r,24,'2023-01-01'),1);
  assert.equal(label(r,24,'2022-12-31'),null);
  assert.equal(label({...r,applied:null},24,'2026-12-23'),null);
  assert.equal(label({...r,applied:null,absentThrough:'2023-01-01'},24,'2026-12-23'),0);
  assert.equal(evaluate({asOf:'2025-07-15'}).n,2);
  assert.equal(evaluate({asOf:'2025-07-16'}).n,3);
  assert.equal(evaluate({asOf:'2020-06-30'}).baseline,null);
});
test('The original TPP stays distinct. PACER Plus is a pre-cutoff trial.',()=>{
  const t=train(24);
  assert.deepEqual(t.map(x=>x.rate),[10/11,0,0,6/10]);
  assert.equal(t.flatMap(t=>t.rows).length,42);
  assert.deepEqual(train(36).map(t=>t.id),['ANZ','TPP']);
  assert.equal(expand(get('PAC')).find(r=>r.id==='VU').signed,'2017-09-07');
});
test('Held-out events and late historical outcomes cannot alter fitted predictions.',()=>{
  const episodes=structuredClone(data.episodes);
  const c=episodes.find(e=>e.id==='CPT');
  c.links['2025-01-01']=c.links['2021-09-19']; delete c.links['2021-09-19'];
  const u=episodes.find(e=>e.id==='UK');
  u.links['2024-12-16']=u.links['2026-09-01'];delete u.links['2026-09-01'];
  const a=evaluate(),b=evaluate({episodes});
  const extract=x=>x.tests.flatMap(t=>t.rows.map(r=>[r.baseline,r.candidate]));
  assert.deepEqual(extract(a),extract(b));
  assert.deepEqual(a.training,b.training);
  assert.notEqual(a.baseline,b.baseline);
  assert.notEqual(a.tests[2].hits,b.tests[2].hits);
});
test('A permutation of display order does not affect scores.',()=>{
  const x=evaluate();
  const episodes=structuredClone(data.episodes).reverse();
  for(const e of episodes) for(const k in e.links) e.links[k]=e.links[k].split(' ').reverse().join(' ');
  const y=evaluate({episodes});
  approx(x.baseline,y.baseline); approx(x.candidate,y.candidate);
});
test('Agreement-weighted Brier and count checks at 24 months',()=>{
  const x=evaluate();
  assert.deepEqual(x.tests.map(t=>t.hits),[11,0,9]);
  approx(x.baseline,92683/338800);
  approx(x.candidate,610559/2129600);
  assert.equal(x.tests.flatMap(t=>t.rows).filter(r=>r.history===0).length,5);
  for(const t of x.tests) {
    approx(t.baseRate,(10/11+6/10)/4);
    for(const r of t.rows) assert.ok(r.candidate>=0 && r.candidate<=1);
  }
  assert.ok(x.microCandidate>x.microBase);
  const strict=evaluate({separateFamily:true});
  assert.ok(strict.candidate<strict.baseline);
  assert.deepEqual(strict.tests[0],x.tests[0]);
});
test('Tie credit, no invented zero and no AUC without a contrast',()=>{
  const [r,p,u]=evaluate().tests;
  assert.equal(legacy().PH.points,8.75);
  assert.equal(p.rows.find(z=>z.id==='CO').affinity,null);
  assert.equal(p.oldRank.auc,null);
  assert.equal(rank([{y:1,x:0},{y:0,x:0}],'x').auc,0.5);
  approx(r.oldRank.auc,27/33); approx(u.oldRank.auc,17.5/18);
  assert.equal(u.oldRank.ties,1);
  assert.equal(evaluate({h:12}).tests.every(x=>x.oldRank.auc===null),true);
});
test('Date disputes are explicit and leave the main data intact',()=>{
  const a=evaluate({alt:true});
  assert.equal(a.tests[2].hits,8);
  approx(a.tests[2].oldRank.auc,19.5/24);
  assert.equal(evaluate().tests[2].hits,9);
});
test('The three procedural checks use notification inputs independently of observed start',()=>{
  const [r,s,u]=report().rules;
  assert.deepEqual([r.start,s.start,u.start],['2022-01-01','2025-05-03','2024-12-15']);
  assert.deepEqual([r.errorDays,s.errorDays,u.errorDays],[0,0,0]);
  assert.deepEqual(r.pools.map(x=>x.block),[5,3]);
  assert.equal(s.pools[0].block,3);
  assert.equal(u.pools[0].block,6);
  assert.deepEqual(r.pools.map(x=>x.delay),[1,2]);
  assert.equal(s.pools[0].delay,1);
  assert.equal(u.pools[0].delay,3);
  const recoded=structuredClone(data.milestones.RCEP);
  recoded.pools[0].approvals='VN TH SG LA KH BN';
  assert.equal(procedure(get('RCEP'),recoded).start,r.start);
  recoded.pools[0].approvals+=' BN';
  assert.throws(()=>procedure(get('RCEP'),recoded));
  assert.equal(u.unanimous,'2026-09-01');
  assert.equal(days(u.start,u.unanimous),625);
  assert.equal(procedure(get('UK'),{...data.milestones.UK,threshold:'2024-10-17'}).errorDays,-1);
});
test('Pacific instrument, partner and direction counts stay distinct',()=>{
  const r=islands();
  assert.equal(r.length,13);
  assert.equal(r.filter(x=>x.listed).length,12);
  assert.equal(r.filter(x=>x.signed).length,9);
  assert.equal(r.filter(x=>x.effective).length,8);
  assert.equal(islands('2019-05-31').filter(x=>x.effective).length,0);
  assert.equal(islands('2020-12-13').filter(x=>x.effective).length,6);
});
test('Future checks have no outcome labels and never enter the three evaluations',()=>{
  const f=forward();
  assert.equal(f.scheduled,'2027-05-13');
  assert.equal(f.windowEnd,'2028-11-27');
  assert.deepEqual(f.cohort.map(x=>x.affinity),[0.25,0.24,null]);
  assert.deepEqual(evaluate().tests.map(x=>x.id),['RCEP','PAS','UK']);
});
