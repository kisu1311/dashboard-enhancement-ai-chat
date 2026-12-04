"""Build askai-stage.html: the Ask AI chat panel (index.html's ai* panel, named Mira AI on 3 Dec 2026) for the Module Work
artifact's Mira AI section. The panel was MOVED OUT of the prototype on 3 Dec 2026 ("Ask AI related all UI and flow move to my
artifact view"): every door into it was removed from index.html, so this stage is built from the index.html of BEFORE that removal.

Run:  python3 build_askai_stage.py <path to the pre-removal index.html>
      e.g. git show <commit before the move>:index.html > /tmp/idx.html && python3 build_askai_stage.py /tmp/idx.html

The artifact passes window.__MXSPEC = { key:'askai', v, theme } (the Mira AI stage's spec name); v picks the state:
  ''      empty state             'sum'   dashboard summary (narrated flow)   'widget'  a widget's ✦ summary
  'build' a widget build          'clar'  the clarifier (stepped questions)    'dash'    create-dashboard plan + approval
  'logs'  in the Log Explorer     'full'  full screen                          'hist'    the chat-name menu (conversations)"""
import re, sys, datetime, pathlib
H = pathlib.Path(__file__).resolve().parent; D = H.parent.parent
src = sys.argv[1] if len(sys.argv) > 1 else None
if not src: sys.exit('give the pre-removal index.html path (see the docstring)')
d = open(src, encoding='utf-8').read()
assert 'id="aiPanel"' in d and 'function aiOpen(' in d, 'that index.html has no Ask AI panel'

i = d.rfind('<!-- Agentation')
if i > 0:
    j = d.find('</script>', i) + 9; d = d[:i] + d[j:]
d = re.sub(r'<script src="_variants\.js"></script>', '', d)
d = d.replace('src="_ds/observeops-elements.umd.js"', 'src="mira-ds.js"')
for f in ['setting-nav.js', '_ds/colresize.js', '_ds/card-hover.js']:
    tag = '<script src="%s"></script>' % f
    if tag in d:
        body = (D / f).read_text(encoding='utf-8').replace('</script', '<\\/script')
        d = d.replace(tag, '<script>/* inlined %s */\n%s\n</script>' % (f, body))
shim = ("<script>(function(){try{var k='__t';localStorage.setItem(k,k);localStorage.removeItem(k);}catch(e){var m={};"
        "var s={getItem:function(k){return k in m?m[k]:null},setItem:function(k,v){m[k]=String(v)},removeItem:function(k){delete m[k]},clear:function(){m={}},key:function(i){return Object.keys(m)[i]||null},get length(){return Object.keys(m).length}};"
        "try{Object.defineProperty(window,'localStorage',{value:s,configurable:true})}catch(e2){}}})();</script>")
drv = r"""<script>
/* Module Work stage: __MXSPEC = { key:'askai', v, theme } opens the Ask AI (Mira AI) chat panel on one state */
(function(){ var S=window.__MXSPEC||{key:'askai',v:''}; var de=document.documentElement; de.classList.add('akhide');
  function show(){ de.classList.remove('akhide'); } setTimeout(show,6000);
  function go(n){ try{
      if(typeof aiOpen!=='function'||typeof WIDGETS==='undefined'){ if(n<40) return setTimeout(function(){go(n+1)},150); show(); return; }
      if(typeof setTheme==='function') setTheme(S.theme==='light'?'light':'dark');
      var v=S.v||'';
      if(v==='logs'){ selectModuleByName('Log Explorer'); setTimeout(function(){ aiOpen('logs'); show(); },500); return; }
      if(v==='widget'){ var L=WIDGETS[curG]||[], ix=-1; for(var i=0;i<L.length;i++){ if(L[i]&&L[i].t==='cmp'){ ix=i; break; } }
        if(ix<0) for(var j=0;j<L.length;j++){ if(L[j]&&L[j].t!=='aisum'&&L[j].t!=='freetext'){ ix=j; break; } }
        openWAI(curG, ix<0?0:ix); show(); return; }
      aiOpen();
      if(v==='sum') aiPush('Give me a summary of this dashboard');
      else if(v==='build') aiPush('Build a line chart of memory usage for the last 24h');
      else if(v==='clar') aiPush('Build a time-series widget for');
      else if(v==='dash') aiPush('Create a dashboard called Network health');
      else if(v==='full'){ if(typeof aiLaySet==='function') aiLaySet('full'); else aiFsTog(); aiPush('Give me a summary of this dashboard'); }
      else if(v==='hist'){ aiPush('Give me a summary of this dashboard');
        setTimeout(function(){ var t=document.querySelector('#aiPanel .aihttl'); if(t&&typeof aiChatMenu==='function') aiChatMenu({stopPropagation:function(){},currentTarget:t,target:t}); },7500); }
      show();
    }catch(e){ show(); document.title='ERR '+e.message; } }
  window.addEventListener('load',function(){ setTimeout(function(){go(0)},900); });
})();
</script>"""
stamp = datetime.datetime.now().strftime('%d %b %H:%M')
css = ('<style id="ak-stage-css">.vs-switch{display:none!important}html.akhide body{visibility:hidden}'
       'html.akhide::after{content:"Loading\\2026";position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font:13px Inter,sans-serif;color:#8e9fbc;background:#07101f}</style>')
d = d.replace('<head>', '<head><meta name="mx-build" content="askai ' + stamp + '">' + shim, 1).replace('</head>', css + '</head>', 1)
k = d.rfind('</body>'); d = d[:k] + drv + d[k:]
(H / 'askai-stage.html').write_text(d, encoding='utf-8')
print('askai-stage.html', len(d), stamp)
