#!/usr/bin/env python3
"""Build the tablet app.

  python3 build.py

Reads app.html (the source) and writes:
  dist/app.html    the app with its fonts built in and a version stamp. This is the file to publish at the
                   update address; the tablet downloads it from there.
  dist/index.html  what goes on the tablet: a small loader with a copy of dist/app.html inside. It starts
                   the newest version it has (built-in, or one downloaded from the update address), and
                   falls back to the built-in copy if a downloaded version fails to start twice.
"""
import base64
import datetime
import pathlib
import re
import zoneinfo

here = pathlib.Path(__file__).resolve().parent
src = (here / 'app.html').read_text()
version = datetime.datetime.now(zoneinfo.ZoneInfo('America/Los_Angeles')).strftime('%Y.%m.%d.%H%M')


def font(name):
    return base64.b64encode((here / 'fonts' / name).read_bytes()).decode()


faces = (
    '<style>/* fonts built in so the screen looks right with no internet (SIL Open Font License) */\n'
    '@font-face{font-family:"Space Grotesk";font-weight:500 700;font-display:swap;'
    f'src:url(data:font/woff2;base64,{font("space-grotesk-latin.woff2")}) format("woff2")}}\n'
    '@font-face{font-family:"IBM Plex Mono";font-weight:500;font-display:swap;'
    f'src:url(data:font/woff2;base64,{font("ibm-plex-mono-500-latin.woff2")}) format("woff2")}}\n'
    '</style>'
)
app, n = re.subn(r'<!--FONTS-->.*?<!--/FONTS-->', lambda m: faces, src, flags=re.S)
assert n == 1, 'font marker missing in app.html'
app, n = re.subn(r'<meta name="app-version" content="[^"]*">', f'<meta name="app-version" content="{version}">', app)
assert n == 1, 'version meta missing in app.html'

bundled = app.replace('</script', '<\\/script')
assert '<\\\\/script' not in app

loader = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tool trailer screen</title>
<style>html,body{{background:#000;color:#ebe9e0;margin:0}}</style>
</head>
<body>
<!-- Built-in copy of the app, version {version}. -->
<script type="text/plain" id="bundled">{bundled}</script>
<script>
(function () {{
  var html = document.getElementById('bundled').textContent.replace(/<\\\\\\/script/gi, '<' + '/script');
  var builtIn = (html.match(/name="app-version" content="([^"]+)"/) || [])[1] || '';
  var ls = null;
  try {{ ls = window.localStorage; }} catch (e) {{}}
  if (ls && !/[?#&]builtin/.test(location.href)) {{
    var cached = ls.getItem('tt.app'), cv = ls.getItem('tt.appver') || '';
    if (cached && cv > builtIn) {{
      var boots = +(ls.getItem('tt.appboots') || 0);
      if (ls.getItem('tt.appok') === cv || boots < 2) {{
        if (ls.getItem('tt.appok') !== cv) ls.setItem('tt.appboots', boots + 1);
        html = cached;
      }} else {{
        // the downloaded version failed to start twice: drop it and use the built-in copy
        ls.removeItem('tt.app'); ls.removeItem('tt.appver'); ls.removeItem('tt.appboots');
      }}
    }} else if (cached && cv <= builtIn) {{
      ls.removeItem('tt.app'); ls.removeItem('tt.appver'); ls.removeItem('tt.appboots');   // this file is newer
    }}
  }}
  window.addEventListener('DOMContentLoaded', function () {{
    document.open(); document.write(html); document.close();
  }}, {{once: true}});
}})();
</script>
</body>
</html>
'''

out = here / 'dist'
out.mkdir(exist_ok=True)
(out / 'app.html').write_text(app)
(out / 'index.html').write_text(loader)
print(f'version {version}: dist/app.html {len(app) // 1024} KB, dist/index.html {len(loader) // 1024} KB')
