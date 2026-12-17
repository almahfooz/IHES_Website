from pathlib import Path
import base64
import json
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
subprocess.run([sys.executable, str(root / 'src/site.py')], check=True)
subprocess.run([sys.executable, str(root / 'scripts/resources.py')], check=True)
if sys.argv[1:] == ['--static']:
    print('Built the offline website in dist/website.')
    sys.exit(0)
catalogue = json.loads((root / 'src/content.json').read_text())
types = {'.html':'text/html; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.xml':'application/xml; charset=utf-8','.txt':'text/plain; charset=utf-8','.svg':'image/svg+xml','.webp':'image/webp','.pdf':'application/pdf'}
assets = {}
for file in sorted((dist / 'website').rglob('*')):
    if not file.is_file():
        continue
    binary = file.suffix in ('.webp', '.pdf')
    path = '/' + file.relative_to(dist / 'website').as_posix()
    assets[path] = {'type':types[file.suffix],'binary':binary,'body':base64.b64encode(file.read_bytes()).decode() if binary else file.read_text()}
(dist / 'server').mkdir(parents=True,exist_ok=True)
(dist / 'server/index.js').write_text('const assets = '+json.dumps(assets,ensure_ascii=False)+';\nconst catalogue = '+json.dumps(catalogue,ensure_ascii=False)+';\n'+(root / 'src/worker.mjs').read_text())
(dist / '.openai').mkdir(exist_ok=True)
shutil.copy2(root / '.openai/hosting.json', dist / '.openai/hosting.json')
shutil.copytree(root / 'drizzle', dist / 'drizzle', dirs_exist_ok=True)
print(f'Built {len(assets)} website files.')
