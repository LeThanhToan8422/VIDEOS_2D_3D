"""Gửi một bài lên một nền tảng, không bao giờ gửi trùng.

Thứ tự bắt buộc: (1) hỏi nền tảng xem bài đã có chưa; (2) ghi 'submitting' vào sổ VÀ lưu bền (commit + push trên GitHub);
(3) mới gửi. Lỗi mà không chắc đã gửi hay chưa thì ghi 'unknown'; lượt sau hỏi lại nền tảng, chỉ gửi lại khi đã đủ lâu mà vẫn không thấy."""
import datetime as dt, os, subprocess
from core.publishing import channel as ch
from core.publishing.errors import NotSent


STOP_AFTER = 3      # lỗi liên tiếp của một nền tảng thì nghỉ hết lượt


class CheckpointFailed(Exception):
    """không lưu bền được sổ đăng: dừng cả lượt, không gửi gì thêm"""


def git_checkpoint(root=None):
    """trên GitHub Actions máy bị huỷ sau mỗi lượt, nên sổ phải nằm trên repo trước khi gửi"""
    root = root or ch.ROOT
    def git(*args):
        r = subprocess.run(['git', '-C', str(root), '-c', 'user.name=studio-bot', '-c', 'user.email=studio-bot@users.noreply.github.com', *args],
                           capture_output=True, text=True, encoding='utf-8', timeout=120)
        if r.returncode:
            if args[0] == 'pull': subprocess.run(['git', '-C', str(root), 'rebase', '--abort'], capture_output=True)
            raise CheckpointFailed(f'git {args[0]}: {r.stderr.strip()[:300]}')
        return r.stdout
    git('add', *sorted(p.relative_to(root).as_posix() for p in root.glob('series/*/publish')))     # không có shell để bung dấu *
    if git('diff', '--cached', '--name-only').strip(): git('commit', '-m', 'publish: state')
    git('pull', '--rebase', '--autostash'); git('push')


def age_minutes(entry, now):
    try: return (now - dt.datetime.fromisoformat(entry['at'])).total_seconds()/60
    except (KeyError, ValueError, TypeError): return None


def deliver(adapter, it, se, st, due, checkpoint, now=None):
    """Trả về (kết quả, ghi chú): 'sent' | 'found' | 'wait' | 'blocked' | 'error' | 'unknown'. Ghi sổ series sau mỗi bước."""
    now = now or dt.datetime.now(dt.timezone.utc)
    p = adapter.name; row = st.setdefault(it['id'], {}); old = row.get(p, {})
    if old.get('state') in ch.DONE: return 'found', old.get('id')

    def put(entry):
        row[p] = entry; se.save('state.json', st)

    title = old.get('title') or it['title']
    try: found = adapter.find(it, se, list(dict.fromkeys([title, it['title']])))
    except Exception as e:                                        # không hỏi được thì không được gửi
        return 'blocked', f'không đối chiếu được: {e}'
    if found:
        put(found); return 'found', found['id']

    tries = old.get('tries', 0)
    unsure = old.get('state') in ('submitting', 'unknown') or (old.get('state') == 'error' and not old.get('safe'))
    if unsure:
        age = age_minutes(old, now)
        if age is None:                                            # bài lỗi kiểu cũ, không rõ lúc nào: bắt đầu tính từ bây giờ
            put({**old, 'state': 'unknown', 'at': now.isoformat(timespec='seconds'), 'title': title})
            return 'wait', 'chưa rõ đã đăng chưa; chờ rồi đối chiếu lại'
        if age < ch.CFG['resend_after_minutes']: return 'wait', f'chưa rõ đã đăng chưa; mới {age:.0f} phút, chờ'
    if tries >= ch.CFG['max_attempts']: return 'blocked', f'đã thử {tries} lần, cần xem tay: {old.get("error", "")}'

    base = {'at': now.isoformat(timespec='seconds'), 'title': it['title'], 'tries': tries + 1}
    try: prepared = adapter.prepare(it, se, due)
    except Exception as e:                                        # chưa gửi gì
        put({**base, 'state': 'error', 'safe': True, 'error': str(e)[:300]}); return 'error', str(e)
    put({**base, 'state': 'submitting'})
    checkpoint()                                                  # ném lỗi thì chưa gửi gì
    try: result = adapter.send(it, se, due, prepared)
    except NotSent as e:
        put({**base, 'state': 'error', 'safe': True, 'error': str(e)[:300]}); return 'error', str(e)
    except BaseException as e:
        put({**base, 'state': 'unknown', 'error': f'{type(e).__name__}: {e}'[:300]})
        if not isinstance(e, Exception): raise
        return 'unknown', str(e)
    put(result)
    checkpoint()
    return 'sent', result['id']


def adapters(platforms):
    from core.publishing.buffer import Buffer
    from core.publishing.youtube import YouTube
    cache = {}
    return [YouTube() if p == 'youtube' else Buffer(p, cache) for p in platforms]


def run(platforms, go=False, one_day_ahead=False, at=None, local_ok=False, checkpoint=None, ads=None):
    from core.publishing import youtube
    in_ci = os.environ.get('GITHUB_ACTIONS') == 'true'
    if go and not in_ci and not local_ok and not checkpoint:
        raise SystemExit('Đăng thật chỉ chạy trên GitHub Actions (sổ đăng ở đó). Muốn đăng từ máy này thì thêm --local, và tự đẩy sổ lên sau.')
    checkpoint = checkpoint or (git_checkpoint if in_ci else lambda: None)
    every = {s.id: s for s in ch.all_series()}
    states = {sid: se.state() for sid, se in every.items()}
    ok = [sid for sid, se in every.items() if se.ok]
    queues = {sid: ch.pending(states[sid], platforms, every[sid]) for sid in ok}
    ads = ads or adapters(platforms)
    yt = next((a for a in ads if a.name == 'youtube'), None)
    failed = []; streak = {}                                      # nền tảng -> số lỗi liên tiếp trong lượt này
    if not any(queues.values()): print('Không còn gì để đăng (chưa có tập mới render xong / đã đăng hết).')
    for it, day in ch.schedule(states, queues, ok, one_day_ahead):
        se = every[it['series']]; st = states[se.id]
        due = dt.datetime.fromisoformat(at).replace(tzinfo=ch.VN) if at else ch.when(it, day)
        st.setdefault(it['id'], {})['day'] = day.isoformat()
        st.setdefault('days', {}).setdefault(it['ep'], day.isoformat())
        for ad in ads:
            if st[it['id']].get(ad.name, {}).get('state') in ch.DONE: continue
            print(f"{'GỬI' if go else 'CHẠY THỬ'} {it['id']:9} -> {ad.name:8} hẹn {due.isoformat(timespec='minutes')}  {it['title'][:50]}")
            if not go: continue
            if streak.get(ad.name, 0) >= STOP_AFTER:               # ngắt mạch: nền tảng đang hỏng thì không dồn thêm, lượt sau thử lại
                print(f'   bỏ qua: {ad.name} vừa lỗi {STOP_AFTER} lần liên tiếp'); failed.append(f"{se.id}/{it['id']}/{ad.name} (skipped)"); continue
            outcome, note = deliver(ad, it, se, st, due, checkpoint)
            streak[ad.name] = 0 if outcome in ('sent', 'found') else streak.get(ad.name, 0) + (outcome in ('error', 'unknown') or str(note).startswith('không đối chiếu'))      # bài kẹt vì quá số lần thử không tính
            print(f'   {outcome}: {str(note)[:200]}')
            if outcome not in ('sent', 'found'): failed.append(f"{se.id}/{it['id']}/{ad.name} ({outcome})")
    if go and yt:
        for sid, se in every.items():
            if any(k != 'days' for k in states[sid]): youtube.sync_playlists(yt.tok, states[sid], se)
    if not go: print('\n(chạy thử, chưa gửi gì; thêm --go để gửi thật)')
    if failed: raise SystemExit(f"ĐĂNG CHƯA XONG {len(failed)} bài: {', '.join(failed)}")        # để GitHub báo thất bại và gửi thư
