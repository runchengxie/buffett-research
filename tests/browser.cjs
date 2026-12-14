const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.BROWSER_PATH});
 try{
  for (const width of [375,1240]){
   const p=await b.newPage({offline:true,viewport:{width,height:840}});
   const errors=[];p.on('pageerror',e=>errors.push(e));
   await p.goto(pathToFileURL(process.argv[2]).href);
   assert.equal(await p.locator('article').count(),1);
   assert.doesNotMatch(await p.innerText('body'),/235 美元|2\.87 美元/);
   await p.fill('#cut','2015-05-27');
   assert.equal(await p.locator('article').count(),0);
   for(const [date,n] of [['2015-05-28',1],['2015-07-28',2],['2015-08-10',3],['2016-01-29',4]]){
    await p.fill('#cut',date);
    assert.equal(await p.locator('article').count(),n);
   }
   await p.fill('#cut','2015-07-09');
   assert.doesNotMatch(await p.innerText('#hits'),/235|2\.87/);
   await p.fill('#query','动视暴雪');
   assert.equal(await p.locator('article').count(),0);
   await p.fill('#cut','2022-05-02');
   assert.equal(await p.locator('article').count(),1);
   await p.fill('#multiple','20');
   assert.match(await p.innerText('#price'),/213.20/);
   await p.click('#answer');
   assert.match(await p.innerText('#later'),/21.80/);
   assert.match(await p.innerText('#income'),/96.18/);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
   assert.deepEqual(errors,[]);
   console.log(width,'offline passed');
  }
 }finally{await b.close()}
})()
