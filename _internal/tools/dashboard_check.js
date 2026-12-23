const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const html=fs.readFileSync("reports/dashboard.html","utf8");
const ids={};
for(const [,id] of html.matchAll(/id="(\w+)"/g)) ids[id]={value:"All"};
Object.assign(ids.cap,{value:"5"});
let blob,clicked=false;
const context={document:{getElementById:id=>ids[id],createElement:()=>({click(){clicked=true}})},
 Blob,URL:{createObjectURL:b=>{blob=b;return "test"},revokeObjectURL(){}},setTimeout:f=>f()};
const run=s=>vm.runInNewContext(s,context);
run(html.split("<script>")[1].split("</script>")[0]);
ids.reset.onclick();
const expected=[["All",[733,3837.5,4253,4375.5,4018.5]],["no history",[3051.5,4857.5,4687,4470.5,4068]],["prior",[-2318.5,-1020,-434,-95,-49.5]]];
for(const [history,nets] of expected){
 ids.hist.value=history;
 for(let i=0;i<5;i++){ids.cap.value=String(i+3);run("page="+i+";draw()");
 assert.ok(!/NaN|undefined/.test(ids.view.innerHTML));
 assert.ok(ids.finance.innerHTML.includes(nets[i].toLocaleString("en-US")));}
}
ids.channel.value="cellular";ids.hist.value="All";ids.cap.value="5";ids.cap.onchange();
assert.match(ids.note.textContent,/180 observed/);
ids.reset.onclick();ids.export.onclick();
assert.ok(clicked);
blob.text().then(s=>{assert.equal(s.split("\r\n").length,6);assert.ok(s.includes("4375.5,122.5"));});
for(const loss of [0,.1,.25,.5,.75,1]){
 ids.loss.value=String(loss);ids.loss.onchange();
 assert.ok(!/NaN|Infinity/.test(ids.finance.innerHTML));
}
console.log("Five pages, three cohorts, cellular, limits, six loss rates and CSV checked");

const source=fs.readFileSync("data/bank_raw.csv","utf8").trim().split(/\r?\n/).slice(1)
 .map(row=>row.replaceAll('"','').split(';'));
let checks=0;
for(const [history] of expected){
 const subset=source.filter(r=>history==="All"||(history==="prior" ? +r[14]>0 : +r[14]===0));
 const byCap=[3,4,5,6,7].map(k=>{
   const affected=subset.filter(r=>+r[12]>k);
   const e=affected.reduce((a,r)=>a+Number(r[12]),0)-k*affected.length;
   return [e,affected.filter(r=>r[16]==="yes").length];
 });
 for(const avoid of [.5,1])for(const loss of [0,.1,.25,.5,.75,1])for(const value of [100,250]){
   ids.hist.value=history;ids.avoid.value=String(avoid);ids.loss.value=String(loss);ids.value.value=String(value);
   ids.loss.onchange();ids.export.onclick();
   const snapshot=blob;
   const expectedRows=byCap.map(([e,w])=>[avoid*e-loss*w*value,loss?avoid*e/(loss*w):null]);
   snapshot.text().then(csv=>{
     let previous=null;
     csv.trimEnd().split("\r\n").slice(1).forEach((row,i)=>{
       const col=row.split(","),[net,be]=expectedRows[i];
       assert.ok(Math.abs(+col[10]-net)<1e-7);
       assert.ok(previous===null?col[11]==="":Math.abs(+col[11]-net+previous)<1e-7);
       assert.ok(be===null?col[12]==="":Math.abs(+col[12]-be)<1e-7);
       previous=net;checks++;
     });
   });
 }
}
process.on("beforeExit",()=>{assert.equal(checks,360);console.log("360 CSV economics rows matched raw data")});
