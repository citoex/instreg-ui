'use strict';
// A separate adapter for the historical ranking. The React calculator stays intact.
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { createHash } = require('node:crypto');
const data = require('./evidence.json');

function assert(ok, message) { if (!ok) throw Error(message); }
const mean = a => a.length ? a.reduce((x,y) => x+y, 0) / a.length : null;
const min = a => [...a].sort()[0];
const max = a => [...a].sort().at(-1);
const day = d => d.toISOString().slice(0,10);
function date(s) {
  const d = new Date(s+'T00:00:00Z');
  assert(Number.isFinite(d.getTime()) && day(d) === s, 'Bad ISO date '+s);
  return d;
}
function months(s,h) {
  const d = date(s), n = d.getUTCDate();
  d.setUTCDate(1);
  d.setUTCMonth(d.getUTCMonth()+h);
  const last = new Date(d);
  last.setUTCMonth(last.getUTCMonth()+1,0);
  d.setUTCDate(Math.min(n,last.getUTCDate()));
  return day(d);
}
const plusDays = (s,n) => day(new Date(+date(s)+86400000*n));
const days = (a,b) => (+date(b)-date(a))/86400000;

function legacy() {
  const buf = readFileSync(join(__dirname,'../../src/data/Affinity.csv'));
  assert(createHash('sha256').update(buf).digest('hex') ===
    '1707fdfc40a7ba6e393f84c15c4a2f374d343ffad9f82b75b08dd033ae08d36a',
    'Historical input changed. Use the pinned revision and preserve CSV line endings.');
  const raw=buf.toString('utf8').replace(/^\uFEFF/,'').trim().split(/\r?\n/);
  const appTable=readFileSync(join(__dirname,'../../src/data/Affinity.js'),'utf8');
  // Parse only the simple literal table in this revision. Do not execute imported data.
  const entries=JSON.parse(appTable.replace(/^export const AffinityData = /,'').replaceAll("'",'"'));
  assert(JSON.stringify(entries)===JSON.stringify(raw.map(line=>line.split(','))),'App / CSV mismatch');
  const table = new Map(raw.map(line => {
    const [label,points,value] = line.split(',');
    assert(label && Number.isFinite(+points) && Number.isFinite(+value),'Invalid affinity');
    return [label,{points:+points,affinity:+value}];
  }));
  assert(table.size===35,'Unexpected roster');
  return Object.fromEntries(Object.entries(data.legacyNames).map(([id,name])=>{
    assert(table.has(name),'Missing name '+id);
    return [id,table.get(name)];
  }));
}

// Separate an evidenced non-event by the deadline from a missing or immature window.
function label(row,h,asOf) {
  const end=months(row.signed,h);
  if (end>asOf) return null;
  if (row.applied) return Number(row.applied<=end);
  if (row.absentThrough && row.absentThrough>=end) return 0;
  return null;
}
function expand(e,alt=false) {
  const rows=[];
  const seen=new Set([e.anchor]);
  date(e.signed);
  if(e.absentThrough) date(e.absentThrough);
  for (const [when,ids] of Object.entries(e.links)) {
    for (const id of ids.split(' ')) {
      assert(/^[A-Z]{2}$/.test(id) && !seen.has(id),'Duplicate or invalid participant '+id);
      seen.add(id);
      const signed=e.lateSignatures?.[id] ?? e.signed;
      const applied=(alt && e.id==='UK' ? data.alternateUK[id] : undefined)
                 ?? (when==='pending'?null:when);
      assert(date(signed)>=date(e.signed),'Premature signature');
      if(applied) assert(date(applied)>=date(signed) && applied<=data.audit,'Invalid commencement');
      rows.push({id,signed,applied,absentThrough:applied?null:e.absentThrough??null});
    }
  }
  assert(e.refs.every(k=>data.sources[k]),'Unresolved source for '+e.id);
  // Do not leak event order into the feature or tie order.
  return rows.sort((a,b)=>a.id.localeCompare(b.id,'en'));
}

// The mean over agreements is deliberate. Large memberships do not multiply a treaty vote.
function estimate(training) {
  assert(training.length,'No mature training instruments');
  const rate=mean(training.map(t=>t.rate));
  const live=training.filter(t=>t.rate>0);
  const starts=live.length/training.length;
  const conditional=mean(live.map(t=>t.rate));
  const byId=new Map();
  for (const t of live) for(const {id,y} of t.rows) {
    if(!byId.has(id)) byId.set(id,[]);
    byId.get(id).push(y);
  }
  return {rate,starts,conditional,byId};
}
function predict(fit,id) {
  const history=fit.byId.get(id)??[];
  return {baseline:fit.rate, history:history.length,
    candidate:history.length?fit.starts*mean(history):fit.rate};
}
function rank(rows,field) {
  const ok=rows.filter(x=>x.y!==null && Number.isFinite(x[field]));
  const yes=ok.filter(x=>x.y===1), no=ok.filter(x=>x.y===0);
  let wins=0,ties=0;
  for (const a of yes) for(const b of no) {
    if (a[field]>b[field]) wins++;
    if (a[field]===b[field]) ties++;
  }
  const pairs=yes.length*no.length;
  return {covered:ok.length,pairs,wins,ties,auc:pairs?(wins+ties/2)/pairs:null};
}

function train(h,exclude=[],episodes=data.episodes) {
  return episodes.filter(e=>e.signed<=data.freeze && !exclude.includes(e.id)).flatMap(e=>{
    const rows=expand(e).map(r=>({id:r.id,y:label(r,h,data.freeze)}));
    if (rows.some(r=>r.y===null)) return []; // never admit a partial cohort
    return [{id:e.id,rows,rate:mean(rows.map(r=>r.y))}];
  });
}
function evaluate({h=24,alt=false,exclude=[],separateFamily=false,asOf=data.audit,
                   episodes=data.episodes}={}) {
  assert([12,18,24,36].includes(h),'Unsupported horizon');
  assert(date(asOf)>=date(data.freeze) && asOf<=data.audit,'Invalid outcome cutoff');
  const scores=legacy(), training=train(h,exclude,episodes);
  const tests=[];
  for(const e of episodes.filter(x=>x.signed>data.freeze && x.signed<=asOf)) {
    const fit=estimate(training.filter(t=>!separateFamily ||
      episodes.find(x=>x.id===t.id).family!==e.family));
    const rows=expand(e,alt).map(r=>({
      ...r, applied:r.applied && r.applied<=asOf ? r.applied : null, ...predict(fit,r.id), ...(scores[r.id]??{points:null,affinity:null}),
      deadline:months(r.signed,h),y:label(r,h,asOf)
    }));
    const mature=rows.every(r=>r.y!==null);
    const brier=field=>mature?mean(rows.map(r=>(r[field]-r.y)**2)):null;
    const rankIfComplete=key=>rank(mature?rows:[],key);
    tests.push({id:e.id,anchor:e.anchor,rows,mature,
      hits:mature?rows.reduce((n,r)=>n+r.y,0):null,
      baseRate:fit.rate,activation:fit.starts,conditional:fit.conditional,
      candidateRate:mean(rows.map(r=>r.candidate)),baseLoss:brier('baseline'),
      candidateLoss:brier('candidate'),oldRank:rankIfComplete('affinity'),
      newRank:rankIfComplete('candidate'),rawRank:rankIfComplete('points')});
  }
  const scored=tests.filter(t=>t.mature);
  const macro=key=>mean(scored.map(t=>t[key]));
  return {h,asOf,training,tests,n:scored.length,baseline:macro('baseLoss'),
    candidate:macro('candidateLoss'),microBase:mean(scored.flatMap(t=>t.rows.map(r=>(r.baseline-r.y)**2))),
    microCandidate:mean(scored.flatMap(t=>t.rows.map(r=>(r.candidate-r.y)**2)))};
}

// Conditional replay of the branches actually observed. Dates of political acts are inputs.
// The withholding exercise assumes timely notifications by all non-withholding parties.
function procedure(e,rule=data.milestones[e.id]) {
  const gate=rule.fallbackMonths?months(e.signed,rule.fallbackMonths):e.signed;
  const ready=max([gate,rule.threshold,rule.domestic??e.signed]);
  const start=plusDays(ready,rule.delayDays);
  const observed=min(expand(e).map(r=>r.applied).filter(Boolean));
  const unanimous=rule.unanimous?plusDays(rule.unanimous,rule.delayDays):null;
  const approved=new Set();
  const eligible=new Set([e.anchor,...expand(e).map(x=>x.id)]);
  if (rule.required) {
    assert(rule.required===e.anchor,'Wrong required participant');
    eligible.delete(rule.required);
  }
  const pools=rule.pools.map(p=>{
    assert(Number.isInteger(p.k) && p.k>=1 && p.k<=p.n,'Invalid quota');
    const votes=p.approvals.split(' ');
    for (const id of votes) {
      assert(eligible.has(id) && !approved.has(id),'Unknown or repeated approval '+id);
      approved.add(id);
    }
    assert(votes.length>=p.k && votes.length<=p.n,'Approvals inconsistent with recorded trigger');
    return {...p,block:p.n-p.k+1,delay:votes.length-p.k+1};
  });
  assert(pools.reduce((n,p)=>n+p.n,rule.required?1:0)===expand(e).length+1,'Quota population mismatch');
  return {id:e.id,gate,ready,start,observed,pools,unanimous,
    gap:unanimous?days(start,unanimous):null, errorDays:days(start,observed)};
}
function islands(asOf=data.audit) {
  const e=data.episodes.find(e=>e.id==='PAC');
  const rows=expand(e);
  return data.islands.cohort.split(' ').map(id=>{
    const r=rows.find(x=>x.id===id);
    return {id,listed:data.islands.preferenceList.split(' ').includes(id),
      signed:r?.signed??null,applied:r?.applied??null,
      effective:Boolean(r?.applied && r.applied<=asOf)};
  });
}
function forward() {
  const {DEFA,workingGroups:g}=data.forward;
  const table=legacy();
  return {scheduled:plusDays(DEFA.signature,DEFA.days),
    windowEnd:months(g.opened,g.horizon),
    cohort:g.cohort.map(id=>({id,affinity:table[id]?.affinity??null}))};
}
function report() {
  return {data,forward:forward(),runs:[12,18,24,36].map(h=>evaluate({h})),
    alt:evaluate({alt:true}),family:evaluate({separateFamily:true}),
    omission:train(24).map(t=>{const r=evaluate({exclude:[t.id]});
      return {id:t.id,base:r.baseline,candidate:r.candidate};}),
    rules:data.episodes.filter(e=>data.milestones[e.id]).map(e=>procedure(e)),
    islands:islands(),all:data.episodes.map(e=>({id:e.id,rows:expand(e)}))};
}
module.exports={data,legacy,date,months,days,label,expand,train,estimate,predict,rank,evaluate,procedure,islands,forward,report};
if (require.main===module) {
  const r=report();
  if (process.argv.includes('--json')) console.log(JSON.stringify(r,null,2));
  else {
    for (const v of r.runs) console.log(v.h,'months |',v.training.map(t=>t.id).join('/'),
      '| Brier baseline and candidate',v.baseline.toFixed(5),v.candidate.toFixed(5));
    console.table(r.runs[2].tests.map(t=>({instrument:t.id,hits:t.hits,total:t.rows.length,
      oldAUC:t.oldRank.auc,historyAUC:t.newRank.auc,base:t.baseLoss,history:t.candidateLoss})));
    for (const x of r.rules) console.log(x.id,'rule',x.start,'observed',x.observed);
  }
}
