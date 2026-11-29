#!/usr/bin/env node
"use strict";
// Documentation-only renderer: one small static/mobile layout; source models are
// distinct from scene.json because they describe the skill itself, not an app graph.
const fs=require("node:fs");
const path=require("node:path");
const root=path.resolve(__dirname,"..");
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&apos;");}
function estimatedWidth(text,size){
 let units=0;
 for(const ch of text){if(ch===" ")units+=0.32;else if("MWmw@%".includes(ch))units+=0.96;else if("ilI1|.,:!'".includes(ch))units+=0.37;else if("ABCDEFGHJKLMNOPQRSTUVWXYZ".includes(ch))units+=0.74;else units+=0.64;}
 return units*size;
}
function wrapLines(text,maxWidth,size){
 let lines=[],line="";
 function pushWord(word){
  const next=line ? line+" "+word:word;
  if(estimatedWidth(next,size)<=maxWidth){line=next;return;}
  if(line){lines.push(line);line="";}
  if(estimatedWidth(word,size)<=maxWidth){line=word;return;}
  let part="";
  for(const char of word){
   if(part && estimatedWidth(part+char,size)>maxWidth){lines.push(part);part="";}
   part+=char;
  }
  line=part;
 }
 for(const word of String(text).split(/\s+/).filter(Boolean))pushWord(word);
 if(line)lines.push(line);
 return lines.length ? lines : [""];
}
function textLines(lines,x,y,size,weight,fill,lineHeight){
 return `<text font-family="system-ui, -apple-system, 'Segoe UI', sans-serif" font-size="${size}" font-weight="${weight}" fill="${fill}">${lines.map((l,i)=>`<tspan x="${x}" y="${y+i*lineHeight}">${esc(l)}</tspan>`).join("")}</text>`;
}
function renderDocSvg(d){
 const w=390,cardX=18,cardW=354,margin=18;
 const flow=d.kind==="flow",roles=d.kind==="roles";
 const titleLines=wrapLines(d.title,w-2*margin,24);
 const subtitleLines=wrapLines(d.subtitle,w-2*margin,16);
 const headerY=66,subtitleY=headerY+titleLines.length*30+18;
 let y=subtitleY+(subtitleLines.length-1)*23+42;
 const cards=d.cards.map(([name,detail],i)=>{
  const labelLines=wrapLines(name,cardW-84,18);
  const detailLines=wrapLines(detail,cardW-84,15);
  const detailY=36+labelLines.length*23+12;
  const h=Math.max(110,detailY+(detailLines.length-1)*21+23);
  const item={i,name,detail,labelLines,detailLines,detailY,y,h};
  y+=h+(flow?39:19);
  return item;
 });
 const footer=roles?"Roles, not a dependency sequence. See architecture.md.":flow?
 "Arrows show explanation order, not elapsed time.":"These outputs are alternatives, not process steps.";
 const footerLines=wrapLines(footer,w-2*margin,13);
 const height=y-(flow?39:19)+31+footerLines.length*18+28;
 const out=[
 `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${height}" viewBox="0 0 ${w} ${height}" role="img" aria-labelledby="title description">`,
 `<title id="title">${esc(d.title)}</title>`,
 `<desc id="description">${esc(d.subtitle)}. ${d.cards.map((n,i)=>`${i+1}: ${n[0]}. ${n[1]}`).join(". ")}</desc>`,
 `<rect x="0" y="0" width="${w}" height="${height}" fill="#f8fafc"/>`,
 `<rect x="0" y="0" width="${w}" height="8" fill="#2563eb"/>`,
 textLines(["SVG INFOGRAPHICS"],margin,35,12,"700","#2563eb",18),
 textLines(titleLines,margin,headerY,24,"750","#0f172a",30),
 textLines(subtitleLines,margin,subtitleY,16,"400","#475569",23)
 ];
 for(const item of cards){
   const {i,name,detail,labelLines,detailLines,detailY,y:top,h}=item;
   out.push(`<g aria-label="${esc(name+": "+detail)}">`,
    `<rect x="${cardX}" y="${top}" width="${cardW}" height="${h}" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>`,
    `<rect x="${cardX}" y="${top}" width="6" height="${h}" rx="3" fill="${roles?"#2563eb":i===0?"#2563eb":i===cards.length-1?"#16a34a":"#7c3aed"}"/>`,
    `<circle cx="${cardX+28}" cy="${top+34}" r="17" fill="#dbeafe"/>`,
    `<text x="${cardX+28}" y="${top+40}" text-anchor="middle" fill="#1e40af" font-family="system-ui,sans-serif" font-size="15" font-weight="700">${i+1}</text>`,
    textLines(labelLines,cardX+66,top+36,18,"650","#0f172a",23),
    textLines(detailLines,cardX+66,top+detailY,15,"400","#475569",21),
    `</g>`);
   if(flow&&i<cards.length-1){
    const from=top+h+3,to=cards[i+1].y-8;
    out.push(`<path d="M195 ${from} V${to}" fill="none" stroke="#64748b" stroke-width="2.5" stroke-linecap="round"/>`,
      `<path d="M189 ${to-7} L195 ${to} L201 ${to-7}" fill="none" stroke="#64748b" stroke-width="2.5" stroke-linejoin="round"/>`);
   }
 }
 if(flow && d.title==="QUALITY ASSURANCE LOOP"){
  const source=cards[5],target=cards[4];
  out.push(`<path d="M18 ${source.y+source.h/2} H8 V${target.y+target.h/2} H18" fill="none" stroke="#ea580c" stroke-width="2" stroke-dasharray="4 4"/>`);
 }
 out.push(textLines(footerLines,margin,height-22-(footerLines.length-1)*18,13,"500","#64748b",18),`</svg>\n`);
 return out.join("\n");
}
const models=JSON.parse(fs.readFileSync(path.join(root,"docs/diagrams/models.json"),"utf8"));
const check=process.argv.includes("--check");
let stale=0;
for(const [name,scene] of Object.entries(models)){
 const target=path.join(root,"docs/diagrams",name+".svg");
 const expected=renderDocSvg(scene);
 if(check){
   if(!fs.existsSync(target)||fs.readFileSync(target,"utf8")!==expected){
     console.error("Stale documentation SVG: "+name);
     stale++;
   }
 }else{
   fs.writeFileSync(target,expected,"utf8");
   console.log("Wrote "+target);
 }
}
if(stale)process.exitCode=1;
