from grant_signature import issue, verify
k = b'test only key'
t = issue('report.txt', 20, k)
assert verify(t, k, 19) == 'report.txt'
for token, now in [(t, 20), (t[:-1] + 'x', 1)]:
    try:
        verify(token, k, now)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid grant accepted')
print('Signed grant tests passed')
