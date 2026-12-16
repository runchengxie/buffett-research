import {readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync} from 'node:fs';
import {dirname, resolve, sep} from 'node:path';
import assert from 'node:assert/strict';
import {marked} from 'marked';

const read = path => readFileSync(path, 'utf8');
const locales = JSON.parse(read('templates/pages.json'));
const repo = 'https://github.com/runchengxie/buffett-research';
const pages = new Map();
const out = '_site/';
mkdirSync(out, {recursive:true});
copyFileSync('templates/pages.css', out+'pages.css');
for (const file of ['financial-rows.json', 'sources.json', 'evidence.json']) {
  JSON.parse(read('docs/'+file));
  copyFileSync('docs/'+file, out+file);
}
for (const [lang, ui] of Object.entries(locales)) {
  const suffix = lang === 'zh' ? '.zh-CN.md' : '.md';
  const other = lang === 'zh' ? 'en' : 'zh';
  const docs = Object.entries(ui.cases).map(([slug, [years, summary]]) => {
    const file = 'docs/'+slug+suffix;
    const [heading, nav, ...content] = read(file).trim().split(/\r?\n\r?\n/);
    assert(heading.startsWith('# ') && nav.includes('README'));
    return {slug, years, summary, file, title:heading.slice(2), body:content.join('\n\n')};
  });
  for (const doc of [null, ...docs]) {
    const slug = doc?.slug ?? '';
    const base = slug ? '../../' : '../';
    const url = (language, name='') => base+language+'/'+(name ? name+'/' : '');
    const title = doc?.title ?? ui.intro;
    let html;
    if (doc) {
      const headings = [];
      const article = marked.parse(doc.body)
        .replace(/href="([^"]+)"/g, (_, href) => {
          if (href.startsWith('https://')) return _;
          if (href.endsWith('.json')) return 'href="'+base+href+'"';
          const ref = docs.find(item => item.file === 'docs/'+href);
          assert(ref, href);
          return 'href="'+url(lang,ref.slug)+'"';
        })
        .replace(/<h2>(.*?)<\/h2>/g, (_, text) => {
          const id = 's'+(headings.length+1);
          headings.push('<li><a href="#'+id+'">'+text+'</a></li>');
          return '<h2 id="'+id+'">'+text+'</h2>';
        })
        .replaceAll('<table>', '<div class="scroll" tabindex="0"><table>')
        .replaceAll('</table>', '</table></div>');
      html = '<details><summary>'+ui.sections+'</summary><ol>'+headings.join('')+'</ol></details>'+article;
    } else {
      html = '<p class="intro">'+ui.about+'</p>'+docs.map((item,i) =>
        '<a class="row" href="'+url(lang,item.slug)+'"><small>'+
        (item.slug === 'methods' ? '↳' : '0'+(i+1)+' / '+item.years)+
        '</small><div><h2>'+item.title+'</h2><p>'+item.summary+'</p></div><span aria-hidden="true">↗</span></a>').join('');
    }
    pages.set(lang+'/'+(slug ? slug+'/' : '')+'index.html', `<!doctype html>
<html lang="${lang==='zh'?'zh-CN':'en'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${title} · ${ui.brand}</title>
<link rel="stylesheet" href="${base}pages.css">
<link rel="alternate" hreflang="${other}" href="${url(other,slug)}">
</head><body><header><a href="${url(lang)}">${ui.brand}</a>
<a lang="${other}" href="${url(other,slug)}">${other==='zh'?'简体中文':'English'}</a>
<a href="${repo}">GitHub</a></header>
<main class="${slug?'study':'home'}"><h1>${title}</h1>${html}</main>
<footer><a href="${url(lang)}">${ui.index}</a><a href="${repo}/blob/main/${doc?.file ?? 'README'+suffix}">${ui.source} ↗</a></footer></body></html>`);
  }
}
pages.set('index.html', '<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=en/"><title>Buffett Research</title><a href="en/">English</a> · <a href="zh/">简体中文</a></html>');
for (const [name, html] of pages) {
  mkdirSync(dirname(out+name), {recursive:true});
  writeFileSync(out+name, html);
}
for (const [name, html] of pages) {
  for (const [,href] of html.matchAll(/href="([^"]+)"/g)) {
    if (href.startsWith('https://')) continue;
    if (href.startsWith('#')) assert(html.includes('id="'+href.slice(1)+'"'));
    else {
      const path = resolve(dirname(out+name), href, href.endsWith('/')?'index.html':'');
      assert(path.startsWith(resolve(out)+sep) && existsSync(path), name+' '+href);
    }
  }
}
console.log(pages.size+' HTML pages checked');
