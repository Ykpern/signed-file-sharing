"""Evaluate issued, expired and tampered access grants over a simulated clock without exposing signing secrets in the report."""
import secrets
from grant_signature import issue, verify

def base_run(data):
    key = secrets.token_bytes(32)
    out = []
    for grant in data['grants']:
        token = issue(grant['name'], grant['expires'], key)
        if grant.get('tamper'):
            token = token[:-1] + ('0' if token[-1] != '0' else '1')
        try:
            name = verify(token, key, grant['now'])
            out.append({'file': name, 'valid': True})
        except ValueError as exc:
            out.append({'file': grant['name'], 'valid': False, 'reason': str(exc)})
    return {'grants': out, 'accepted': sum((x['valid'] for x in out)), 'rejected': sum((not x['valid'] for x in out))}


from grant_lifecycle import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
