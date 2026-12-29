"""Khuôn kết quả chung của Agent (đặc tả §5.1). Sai khuôn thì không được ghi nhận."""
STATUS = ('COMPLETED', 'FAILED', 'NEEDS_INPUT')
FIELDS = {'task_id': str, 'agent_id': str, 'status': str, 'summary': str, 'artifacts': list, 'findings': list, 'risks': list,
          'recommendations': list, 'metrics': dict, 'requires_ceo_decision': bool, 'errors': list}


class Invalid(ValueError): pass


def validate(d):
    if not isinstance(d, dict): raise Invalid('không phải object')
    bad = [k for k, t in FIELDS.items() if not isinstance(d.get(k), t)]
    if bad: raise Invalid('thiếu hoặc sai kiểu: ' + ', '.join(bad))
    if d['status'] not in STATUS: raise Invalid(f"status lạ: {d['status']}")
    if set(d) - set(FIELDS): raise Invalid('trường lạ: ' + ', '.join(sorted(set(d) - set(FIELDS))))
    return d
