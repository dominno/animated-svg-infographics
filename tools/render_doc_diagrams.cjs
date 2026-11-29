#!/usr/bin/env node
"use strict";
// Documentation SVG authoring only; not the production infographic renderer.
const fs=require("node:fs");
const path=require("node:path");
const root=path.resolve(__dirname,"..");
function escapeXml(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&apos;");}
function renderDocSvg(d){
 const cardHeight=118, step=144, top=176, end=top+d.cards.length*step+12, h=Math.max(500,end+80),w=800;
 const compare=d.kind!=="flow";
 const roles=d.kind==="roles";
 let out=[`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-labelledby="title description">`,
 `<title id="title">${escapeXml(d.title)}</title><desc id="description">${escapeXml(d.subtitle)}. ${d.cards.map((n,i)=>`${i+1}: ${n[0]}. ${n[1]}`).join(". ")}</desc>`,
 `<rect width="${w}" height="${h}" fill="#f8fafc"/>`,
 `<rect x="0" y="0" width="${w}" height="12" fill="#2563eb"/>`,
 `<text x="54" y="69" fill="#2563eb" font-size="15" font-weight="700" letter-spacing="3.3" font-family="system-ui,sans-serif">ANIMATED SVG INFOGRAPHICS</text>`,
 `<text x="54" y="118" fill="#0f172a" font-size="33" font-weight="800" font-family="system-ui,sans-serif">${escapeXml(d.title)}</text>`,
 `<text x="54" y="154" fill="#475569" font-size="18" font-family="system-ui,sans-serif">${escapeXml(d.subtitle)}</text>`];
 if(!compare){
  out.push(`<g fill="none" stroke="#64748b" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">`);
  for(let i=0;i<d.cards.length-1;i++){let y=top+i*step+cardHeight+6;out.push(`<path d="M400 ${y} V${y+step-cardHeight-13}"/><path d="m391 ${y+step-cardHeight-23} 9 10 9 -10"/>`)}
  if(d.title==="QUALITY ASSURANCE LOOP"){
    let a=top+4*step+60,b=top+step+59;
    out.push(`<path d="M54 ${a} H24 V${b} H54" stroke="#dc7c36" stroke-dasharray="8 7"/>`,
      `<path d="m44 ${b-9} 10 9 -10 9" stroke="#dc7c36"/>`);
  }
  out.push(`</g>`);
 }
 for(let i=0;i<d.cards.length;i++){
  const y=top+i*step;
  const [name,detail]=d.cards[i];
  out.push(`<g>`, `<rect x="54" y="${y}" width="692" height="${cardHeight}" rx="18" fill="#fff" stroke="#cbd5e1" stroke-width="2"/>`,
  `<rect x="54" y="${y}" width="8" height="${cardHeight}" rx="3" fill="${roles?"#2563eb":i===0?"#2563eb":i===d.cards.length-1?"#16a34a":"#7c3aed"}"/>`,
  `<circle cx="97" cy="${y+39}" r="22" fill="#dbeafe"/><text x="97" y="${y+46}" text-anchor="middle" fill="#1e40af" font-family="system-ui,sans-serif" font-size="20" font-weight="700">${String(i+1).padStart(2,"0")}</text>`,
  `<text x="137" y="${y+43}" fill="#0f172a" font-family="system-ui,sans-serif" font-size="25" font-weight="700">${escapeXml(name)}</text>`,
  `<text x="137" y="${y+82}" fill="#475569" font-family="system-ui,sans-serif" font-size="17">${escapeXml(detail)}</text>`,
  `</g>`);
 }
 out.push(`<text x="54" y="${h-38}" fill="#64748b" font-size="15" font-family="system-ui,sans-serif">${roles?"Roles are not a pipeline. For dependency arrows, see docs/architecture.md.":compare?"Cards represent related outputs, not execution stages.":"Arrows show explanation order, not measured execution time."}</text>`, `</svg>\n`);
 return out.join("\n");
}
const models=JSON.parse(fs.readFileSync(path.join(root,"docs/diagrams/models.json"),"utf8"));
const check=process.argv.includes("--check");
let changed=0;
for(const [slug,scene] of Object.entries(models)){
 const dest=path.join(root,"docs/diagrams",slug+".svg");
 const content=renderDocSvg(scene);
 if(check){if(!fs.existsSync(dest)||fs.readFileSync(dest,"utf8")!==content){console.error("Stale: "+dest);changed++}}
 else{fs.writeFileSync(dest,content);console.log("Wrote "+dest)}
}
if(check && changed)process.exitCode=1;
