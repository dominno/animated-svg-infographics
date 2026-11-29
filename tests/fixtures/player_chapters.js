// Isolated navigation contract; not a real browser or assistive technology pass.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
class Element {
  constructor(){ this.listeners={}; this.attrs={}; this.style={}; this.value=""; this.textContent=""; }
  addEventListener(name,fn){ this.listeners[name]=fn; }
  setAttribute(name,val){ this.attrs[name]=val; }
}
const elements={};
for(const name of ["player","play","overview","step","prev","timeline","time","status"])
 elements["asvg-"+name]=new Element();
elements["asvg-player"].querySelectorAll=()=>[];
const spec={
 durationSeconds:2,language:"en",beats:[],
 chapters:[{key:"elements",time:.5},{key:"connections",time:1.0},
           {key:"flow",time:1.5},{key:"overview",time:2}],
 ui:{
  play:"Play",pause:"Pause",playFromStart:"Play from start",playAnimation:"Play animation",
  pauseAnimation:"Pause animation",invalidTime:"Invalid time",timeAria:"{time} / {duration}",
  paused:"Paused",playing:"Playing",complete:"Complete",reducedMotion:"Reduced",
  chapterStatus:"Step {index} of {total}: {title}",
  chapterNames:{elements:"Elements",connections:"Connections",flow:"Flow",overview:"Overview"}
 }
};
elements["asvg-data"]={textContent:JSON.stringify(spec)};
const preference=new Element(); preference.matches=false;
const document={getElementById:id=>elements[id],addEventListener:()=>{},hidden:false};
const window={matchMedia:()=>preference,addEventListener:()=>{}};
vm.runInNewContext(fs.readFileSync(process.argv[2],"utf8"),{
 document,window,performance:{now:()=>1000},
 requestAnimationFrame:()=>1,cancelAnimationFrame:()=>{}
});
const time=()=>window.infographic.getTime();
assert.equal(window.infographic.getChapters().length,4);
const external = window.infographic.getChapters();
external[0].time = -5;
assert.equal(window.infographic.getChapters()[0].time, .5);

for(const expected of [.5,1,1.5,2,.5]){
 elements["asvg-step"].listeners.click();
 assert.equal(time(),expected);
}
assert.equal(elements["asvg-status"].textContent,"Step 1 of 4: Elements");
elements["asvg-prev"].listeners.click();
assert.equal(time(),2);
elements["asvg-prev"].listeners.click();
assert.equal(time(),1.5);
assert.equal(elements["asvg-status"].textContent,"Step 3 of 4: Flow");
window.infographic.renderAt(1);
elements["asvg-step"].listeners.click();
assert.equal(time(),1.5);
window.infographic.renderAt(0.5);
elements["asvg-step"].listeners.click();
assert.equal(time(),1);
preference.matches=true; preference.listeners.change();
assert.equal(time(),2);
assert.equal(elements["asvg-step"].disabled,true);
assert.equal(elements["asvg-prev"].disabled,true);
elements["asvg-step"].listeners.click();
assert.equal(time(),2);
