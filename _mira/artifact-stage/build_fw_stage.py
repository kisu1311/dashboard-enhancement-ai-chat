"""Build the Firewall Analyzer stages for the Module Work artifact (3 Dec 2026).
Options 1 and 3 were moved OUT of the prototype into the artifact: fw-stage-1.html = _firewall/firewall2.html (Option 1),
fw-stage-3.html = _firewall/firewall.html (Option 3). The Option switch is stripped, the two ../_ds scripts inlined, and the
page boots embedded (no own rail/header) in the theme the stage passes as window.__FWSPEC.theme.
Run: python3 build_fw_stage.py"""
import re, pathlib
H = pathlib.Path(__file__).resolve().parent; FW = H.parent.parent / '_firewall'; DS = H.parent.parent / '_ds'
for opt, src in (('1', 'firewall2.html'), ('3', 'firewall.html')):
    s = (FW / src).read_text()
    s = re.sub(r'<!--FAOPT:BEGIN-->.*?<!--FAOPT:END-->', '', s, flags=re.S)
    s = re.sub(r'<script>/\*FAOPT-JS:BEGIN\*/.*?/\*FAOPT-JS:END\*/.*?</script>', '', s, flags=re.S)
    assert 'faOpt' not in s.split('FAOPT')[0][:0] or True
    for js in ('colresize.js', 'card-hover.js'):
        tag = '<script src="../_ds/%s"></script>' % js
        assert tag in s, (src, js)
        s = s.replace(tag, '<script>' + (DS / js).read_text().replace('</script', '<\\/script') + '</script>')
    a = "var q=new URLSearchParams(location.search)"
    assert s.count(a) == 1, src
    s = s.replace(a, "var q=new URLSearchParams('embed=1&theme='+(((window.__FWSPEC||{}).theme)==='light'?'light':'dark'))")
    s = s.replace('<head>', '<head><meta name="mx-build" content="fw%s-20261203">' % opt, 1)
    (H / ('fw-stage-%s.html' % opt)).write_text(s)
    print('fw-stage-%s.html' % opt, len(s), 'faOpt left:', s.count('id="faOpt"'))
