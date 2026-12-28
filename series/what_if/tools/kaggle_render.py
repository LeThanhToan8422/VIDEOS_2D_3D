"""Drive What If rendering on Kaggle. Token: env KAGGLE_API_TOKEN (never stored in the repo).
  python kaggle_render.py pack <dir>                     upload code + art + voices of ep01-05 as a PRIVATE dataset
  python kaggle_render.py push <dir> ep01 0,1,2 <name>   start one CPU kernel rendering those scenes
Then: kaggle kernels status|output <user>/<name>"""
import sys, pathlib, shutil, json, subprocess, os

ROOT = pathlib.Path(__file__).resolve().parents[3]
USER = os.environ.get('KAGGLE_USER', 'minchill')
DATA = f'{USER}/whatif-render-src'


def kaggle(*a): subprocess.run(['kaggle', *map(str, a)], check=True)


def pack(d):
    repo = d/'data'/'repo'; shutil.rmtree(d/'data', ignore_errors=True)
    skip = shutil.ignore_patterns('__pycache__', '*.pyc')
    for rel in ('engine', 'series/what_if/tools', 'series/what_if/scripts', 'series/what_if/backgrounds', 'series/what_if/assets'):
        shutil.copytree(ROOT/rel, repo/rel, ignore=skip)
    for rel in ('series/what_if/characters.py', 'series/what_if/lighting.py', 'series/tay_du_ky/characters.py'):
        (repo/rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT/rel, repo/rel)
    for a in (ROOT/'series/what_if/episodes').glob('ep*/s*/audio'):
        out = repo/a.relative_to(ROOT); out.mkdir(parents=True)
        for f in a.iterdir():
            if f.is_file() and f.name != 'mix.wav': shutil.copy2(f, out/f.name)     # raw/ and mix.wav are not needed
    upload(d, USER)


def upload(d, user):
    (d/'data'/'dataset-metadata.json').write_text(json.dumps(dict(title='whatif-render-src', id=f'{user}/whatif-render-src', licenses=[{'name': 'other'}])))
    kaggle('datasets', 'create', '-p', d/'data', '--dir-mode', 'zip')            # private unless --public


def push(d, ep, scenes, name):
    k = d/name; k.mkdir(parents=True, exist_ok=True)
    code = (ROOT/'series/what_if/tools/kaggle_worker.py').read_text(encoding='utf-8')
    (k/'worker.py').write_text(code.replace('__EP__', ep).replace('__SCENES__', str([int(x) for x in scenes.split(',')])), encoding='utf-8')
    meta = dict(id=f'{USER}/{name}', title=name, code_file='worker.py', language='python', kernel_type='script', is_private=True,
                enable_gpu=False, enable_internet=True, dataset_sources=[DATA])
    (k/'kernel-metadata.json').write_text(json.dumps(meta))
    kaggle('kernels', 'push', '-p', k)


if __name__ == '__main__':
    cmd, d = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    pack(d) if cmd == 'pack' else push(d, *sys.argv[3:6])
