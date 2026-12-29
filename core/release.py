"""Đưa một nhánh sửa lỗi (STAGED) vào bản đang dùng (đặc tả §24):
staging trong worktree riêng -> gộp -> biên dịch, quét khoá, chạy test, thử mở database -> đạt mới fast-forward.
Hỏng ở đâu thì bản đang dùng không đổi. Quay lui bằng commit revert (không xoá lịch sử)."""
import pathlib, py_compile, subprocess, sys, tempfile
from core import db, decisions, privacy, repair

git = repair.git


def checks(tree, changed, test_cmd=None):
    """lý do không đạt, hoặc None"""
    for p in changed:
        f = tree/p
        if not f.exists(): continue
        if 'khoá truy cập' in privacy.scan(f.read_text('utf-8', 'replace')): return f'{p}: có chuỗi giống khoá truy cập'
        if p.endswith('.py'):
            try: py_compile.compile(str(f), doraise=True, cfile=str(tree/'.pyc.tmp'))
            except py_compile.PyCompileError as e: return f'{p}: lỗi cú pháp {e.msg[:200]}'
    py = [str(tree/p) for p in changed if p.endswith('.py') and (tree/p).exists()]
    if py:                                                                # lint: chỉ chặn lỗi chạy là hỏng (pyflakes chưa cài thì bỏ qua)
        r = subprocess.run([sys.executable, '-X', 'utf8', '-m', 'pyflakes', *py], cwd=tree, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
        hard = [l for l in r.stdout.splitlines() if 'undefined name' in l and 'unable to detect' not in l]
        if hard: return 'lint: ' + hard[0][-200:]
    note = typecheck(tree, changed)
    if note: return note
    r = subprocess.run(test_cmd or [sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'], cwd=tree, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=1800)
    if r.returncode: return 'test không qua: ' + r.stderr.strip()[-300:]
    if (tree/'core'/'db.py').exists():                                    # health: bản mới mở được một database trống
        probe = 'import tempfile,pathlib; from core import db; db.connect(pathlib.Path(tempfile.mkdtemp())/"h.db").close()'
        r = subprocess.run([sys.executable, '-X', 'utf8', '-c', probe], cwd=tree, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        if r.returncode: return 'không mở được database: ' + r.stderr.strip()[-300:]


def typecheck(tree, changed):
    """kiểm kiểu khi bản sửa đụng core/ (mypy chưa cài thì bỏ qua)"""
    if not any(p.startswith('core/') and p.endswith('.py') for p in changed): return None
    r = subprocess.run([sys.executable, '-X', 'utf8', '-m', 'mypy', 'core', '--ignore-missing-imports', '--cache-dir', str(tree.parent/'mypy')], cwd=tree, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900)
    errors = [line for line in r.stdout.splitlines() if ': error:' in line]
    if r.returncode and errors: return 'kiểm kiểu: ' + errors[0][-200:]


def apply(con, branch, repo, test_cmd=None, actor='ceo'):
    """(APPLIED|REJECTED, ghi chú, commit cũ)"""
    repo = pathlib.Path(repo); base = git(repo, 'rev-parse', 'HEAD').strip()
    changes = [tuple(x.split('\t', 1)) for x in git(repo, 'diff', '--name-status', '--no-renames', f'{base}...{branch}').splitlines()]
    note = repair.forbidden(changes); new = None
    if not note:
        tree = pathlib.Path(tempfile.mkdtemp())/'staging'
        git(repo, 'worktree', 'add', '--detach', str(tree), base)
        try:
            git(tree, '-c', 'user.name=minchill-engineer', '-c', 'user.email=engineer@localhost', 'merge', '--no-ff', '-qm', f'merge: {branch}', branch)
            note = checks(tree, [p for _, p in changes], test_cmd)
            if not note: new = git(tree, 'rev-parse', 'HEAD').strip()
        finally:
            git(repo, 'worktree', 'remove', '--force', str(tree))
    if new:
        try: git(repo, 'merge', '--ff-only', '-q', new)
        except RuntimeError as e: note, new = f'không fast-forward được: {e}', None
    result = 'APPLIED' if new else 'REJECTED'
    with db.tx(con):
        decisions.record(con, f'release:{branch}:{base[:8]}', actor, {'base': base, 'new': new}, ['áp dụng', 'giữ ở staging'], 'áp dụng' if new else 'giữ ở staging',
                         note or 'đạt mọi kiểm tra', 'không phát sinh lỗi mới', review_days=7)
        db.audit(con, actor, 'release', branch, base, new, note or result)
    return result, note or 'đạt mọi kiểm tra', base


def rollback(con, base, repo, actor='ceo'):
    """quay về nội dung của `base` bằng commit mới; chỉ gỡ đúng lần gộp ngay sau base"""
    repo = pathlib.Path(repo)
    if git(repo, 'rev-parse', 'HEAD^1').strip() != git(repo, 'rev-parse', base).strip(): raise RuntimeError('HEAD không phải lần áp dụng ngay sau mốc này, không tự quay lui')
    git(repo, '-c', 'user.name=minchill-engineer', '-c', 'user.email=engineer@localhost', 'revert', '--no-edit', '-m', '1', 'HEAD')
    with db.tx(con): db.audit(con, actor, 'release.rollback', base, reason='quay lui')
    return git(repo, 'rev-parse', 'HEAD').strip()
