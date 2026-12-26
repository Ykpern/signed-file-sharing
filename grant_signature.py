import base64, hashlib, hmac, json
from pathlib import PurePath

def issue(name, expiry, key):
    if not name or name in {'.', '..'} or '/' in name or ('\\' in name):
        raise ValueError('Simple filename required')
    body = base64.urlsafe_b64encode(json.dumps({'name': name, 'exp': expiry}, separators=(',', ':')).encode())
    mac = hmac.new(key, body, hashlib.sha256).hexdigest().encode()
    return (body + b'.' + mac).decode()

def verify(token, key, now):
    body, signature = token.encode().rsplit(b'.', 1)
    mac = hmac.new(key, body, hashlib.sha256).hexdigest().encode()
    if not hmac.compare_digest(mac, signature):
        raise ValueError('Invalid signature')
    claims = json.loads(base64.urlsafe_b64decode(body))
    if now >= claims['exp']:
        raise ValueError('Expired grant')
    return claims['name']
if __name__ == '__main__':
    import secrets
    k = secrets.token_bytes(32)
    t = issue('report.pdf', 100, k)
    print('Verified:', verify(t, k, 10))
