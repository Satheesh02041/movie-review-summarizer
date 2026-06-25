import httpx, json, time

BASE = 'http://127.0.0.1:8000'

reviews = [
    'The acting was absolutely phenomenal and the cast chemistry was electric.',
    'Visually stunning cinematography with breathtaking shots throughout.',
    'The story is somewhat predictable but still enjoyable overall.',
    'Terrible screenplay - the plot makes no sense and characters have zero development.',
    'Amazing movie! The music was incredible. 5/10',
    'Disappointing direction. The scenes felt disjointed and editing was poor.',
    'The VFX were groundbreaking unlike anything I have seen before.',
    'Good entertainer overall. Nice family film with some funny moments.',
]

# 1. Submit
r = httpx.post(f'{BASE}/api/process/custom', json={'reviews': reviews})
print('Submit:', r.status_code, r.json())
job_id = r.json()['job_id']

# 2. Start processing
r2 = httpx.post(f'{BASE}/api/process/{job_id}')
print('Start:', r2.status_code)

# 3. Poll (max 60s)
for i in range(30):
    time.sleep(2)
    r3 = httpx.get(f'{BASE}/api/status/{job_id}')
    d = r3.json()
    pct = d['progress']
    stage = d['stage']
    status = d['status']
    print(f'  [{i*2}s] {pct}% - {stage} ({status})')
    if status in ('complete', 'error'):
        print('Final status:', status)
        if status == 'error':
            print('Error:', d.get('error'))
        break

# 4. Get summary
r4 = httpx.get(f'{BASE}/api/summary/{job_id}')
if r4.status_code == 200:
    result = r4.json()
    s = result['ai_analysis']['summary']
    print('\n=== SUMMARY ===')
    print('GOOD:', s['good_aspects']['text'][:150])
    print('NEUTRAL:', s['neutral_aspects']['text'][:150])
    print('BAD:', s['bad_aspects']['text'][:150])
    print('Stats:', result['ai_analysis']['stats'])
else:
    print('Summary not ready:', r4.status_code, r4.text[:200])
