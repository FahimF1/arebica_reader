// Arebica -> Latin Bosnian. Letters map one to one, except that the reformed print
// uses one shape for i and j. A frequency-ordered word list settles those.
const MAP={'آ':'a','أ':'a','ا':'a','ب':'b','ڄ':'c','چ':'č','\u088a':'ć','ڃ':'ć','د':'d','ج':'dž','ݗ':'đ','ڠ':'đ','ە':'E','ہ':'E','ه':'H','ھ':'h','ف':'f','غ':'g','ح':'h','خ':'h','ق':'k','ك':'k','ک':'k','ل':'l','ڵ':'lj','م':'m','ن':'n','\u0889':'nj','ݩ':'nj','ڼ':'nj','ۉ':'o','ۆ':'u','پ':'p','ر':'r','س':'s','ش':'š','ت':'t','و':'v','ز':'z','ص':'s','ط':'t','ض':'d','ظ':'z','ذ':'z','ث':'s','ع':'','ژ':'ž','ي':'Y','ی':'Y','ى':'I'};
const PUNCT={'،':',','؛':';','؟':'?','۔':'.'};
const V='aeiou';
let RANK=new Map();
function loadWords(txt){RANK=new Map(txt.split('\n').map((w,i)=>[w,i]))}
// Arabic and Turkish words keep their own spelling in print, without short vowels. Beginnings, longest first.
const STEMS=Object.entries({'طريق':'tarik','اسلام':'islam','عربسق':'arapsk','عرب':'arab','مكتب':'mekteb','مكتەب':'mekteb','كتاب':'kitab','كيتاب':'kitab','مدرسە':'medrese','مدرس':'medres','علما':'ulema','حديث':'hadis','حضرت':'hazreti','عبدالله':'abdullah','سعيد':'seid','حجاج':'hadžadž','خالد':'halid','معلم':'muallim','عثمانل':'osmanl','مصباح':'misbah','قلم':'kalem','ناقص':'nakis','قرآن':'kuran','محمد':'muhamed','معارف':'mearif','وقف':'vakuf','خليف':'halif','عبارۆ':'ibaru','عبارە':'ibare','تربيە':'terbije','عالم':'alim','پيغمبر':'pejgamber','صبيان':'sibjan','افندي':'efendij','حافظ':'hafiz','عمر':'omer','حسن':'hasan','جبير':'džubejr'}).sort((a,b)=>b[0].length-a[0].length);
function skeleton(w){ // Arebica word -> pattern with E/H/Y/I still open
  let s='',c=[...w.normalize('NFC')];
  if(c[0]==='ئ'||(c[0]==='ا'&&(c[1]==='ۆ'||c[1]==='ۉ')))c.shift(); // a silent carrier before e, o, u
  c.forEach((ch,i)=>{let m=MAP[ch]||'';if(m==='H'&&i<c.length-1)m='h';s+=m});
  return s;
}
function candidates(s){
  let out=[''];
  const forms=/^aY./.test(s)?[s.slice(1),s]:s==='aI'||s==='aY'?['I']:[s];
  const all=[];
  for(const f of forms){out=[''];
    for(const ch of f){
      const o=ch==='Y'||ch==='I'?['i','j']:ch==='E'||ch==='H'?['e','h']:[ch];
      if(out.length*o.length>512)out=out.map(x=>x+o[0]);else out=out.flatMap(x=>o.map(y=>x+y));
    }
    all.push(...out)}
  return all;
}
function rule(s){ // no word-list match: decide i/j from the neighbours
  if(/^aY[^aeiouY]/.test(s))s='i'+s.slice(2);
  s=s.replace(/[EH]/g,'e');let r='';
  for(let i=0;i<s.length;i++){const ch=s[i],p=r.slice(-1),n=s[i+1]||'';
    if(ch==='I')r+=(p&&V.includes(p)&&p!=='j')?'j':'i';
    else if(ch==='Y'){
      if(p&&V.includes(p))r+='j';
      else if(n==='Y'||!n||!V.includes(n))r+='i';
      else r+=n==='e'||!p?'j':'i';
    }else r+=ch}
  return r;
}
// Printers' slips: whole words only. Tarik (1909) left the mark off the last letter of što; a librarian caught it.
const SLIPS={'شتو':'što'};
function word(w){
  if(Object.hasOwn(SLIPS,w))return{t:SLIPS[w],sure:true,alts:[]};
  const st=STEMS.find(([a])=>w.startsWith(a));
  if(st){const rest=w.slice(st[0].length);return{t:st[1]+(rest?rule(skeleton('ب'+rest)).slice(1):''),sure:true,alts:[]}}
  const s=skeleton(w);if(!s)return{t:w,sure:false,alts:[]};
  const hit=candidates(s).filter(c=>RANK.has(c)).sort((a,b)=>RANK.get(a)-RANK.get(b));
  return hit.length?{t:hit[0],sure:true,alts:hit.slice(1,4)}:{t:rule(s),sure:!/[YH]/.test(s.slice(0,-1))&&false,alts:[]};
}
function brackets(l){const m=l.match(/[()]/);return m&&m[0]===')'?l.replace(/[()]/g,c=>c==='('?')':'('):l}
function tokens(text){ // -> [{t,src,word,sure,alts}]
  text=text.split('\n').map(brackets).join('\n');
  const out=[];
  for(const p of text.normalize('NFC').replace(/[\u200b\u200d-\u200f\u202a-\u202e\u2066-\u2069\u0640\u064b-\u0652\u0670]/g,'').match(/[\u0620-\u063f\u0641-\u064a\u0671-\u06d3\u06d5\u0750-\u077f\u0870-\u08c7\u200c]+|[^\u0620-\u063f\u0641-\u064a\u0671-\u06d3\u06d5\u0750-\u077f\u0870-\u08c7\u200c]+/g)||[]){
    if(/[\u0620-\u063f\u0641-\u064a\u0671-\u06d3\u06d5\u0750-\u077f\u0870-\u08c7]/.test(p)){
      const r=word(p.replace(/\u200c/g,''));out.push({...r,src:p,word:true});
    }else out.push({t:p.replace(/[٠-٩]/g,d=>d.charCodeAt(0)-1632).replace(/[۰-۹]/g,d=>d.charCodeAt(0)-1776).replace(/[،؛؟۔]/g,c=>PUNCT[c]),word:false});
  }
  return out;
}
const toLatin=t=>tokens(t).map(x=>x.t).join('');
if(typeof module!=='undefined')module.exports={loadWords,toLatin,tokens,rule,skeleton};
