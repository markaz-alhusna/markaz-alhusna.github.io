import json, os, base64, urllib.request, urllib.error
cfg = json.load(open('images/gen/run.json'))
key = os.environ.get('OPENROUTER_API_KEY', '')
print('ключ есть' if key else 'КЛЮЧА НЕТ')
os.makedirs('images/gen/out', exist_ok=True)
# баланс
try:
    r = urllib.request.urlopen(urllib.request.Request('https://openrouter.ai/api/v1/credits', headers={'Authorization': 'Bearer ' + key}), timeout=30)
    print('баланс:', r.read().decode()[:300])
except Exception as e:
    print('баланс: ошибка', e)
if cfg.get('models_audio'):  # СПИСОК моделей, которые слышат звук
    ms=json.load(urllib.request.urlopen('https://openrouter.ai/api/v1/models', timeout=30))['data']
    for m in ms:
        if 'audio' in (m.get('architecture',{}).get('input_modalities') or []): print('audio', m['id'], m['pricing'].get('prompt'), m['pricing'].get('audio'))
def run(job):
    for model in job.get('models', [cfg.get('model')]):
        content = job['prompt']
        if job.get('ref'):
            content = [{'type': 'text', 'text': job['prompt']}]
            for rp in job['ref']:
                b = base64.b64encode(open(rp, 'rb').read()).decode()
                mt = 'image/webp' if rp.endswith('.webp') else 'image/png'
                content.append({'type': 'image_url', 'image_url': {'url': f'data:{mt};base64,{b}'}})
        if job.get('audio'):
            content = [{'type':'text','text':job['prompt']},{'type':'input_audio','input_audio':{'data':base64.b64encode(open(job['audio'],'rb').read()).decode(),'format':'mp3'}}]
        body = {'model': model, 'modalities': ['image', 'text'],
                'messages': [{'role': 'user', 'content': content}]}
        if job.get('audio'): body.pop('modalities'); body['temperature'] = 0
        if job.get('aspect'): body['image_config'] = {'aspect_ratio': job['aspect']}
        req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                     headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        name = job['name'] + '__' + model.replace('/', '_')
        try:
            import time
            for _try in range(40):
                try:
                    res = json.load(urllib.request.urlopen(req, timeout=240)); break
                except urllib.error.HTTPError as e:
                    if e.code in (402, 429) and job.get('audio') and _try < 39: time.sleep(6); continue
                    raise
        except urllib.error.HTTPError as e:
            print(name, 'HTTP', e.code, e.read().decode()[:500]); continue
        except Exception as e:
            print(name, 'ошибка', e); continue
        msg = (res.get('choices') or [{}])[0].get('message', {})
        if job.get('audio'):
            open('images/gen/out/ear-'+job['name']+'.txt','w').write(msg.get('content') or ''); print('ear', job['name'], res.get('usage',{}).get('cost')); continue
        imgs = msg.get('images') or []
        print(name, 'картинок:', len(imgs), '| стоимость:', json.dumps(res.get('usage', {}))[:200], '| текст:', (msg.get('content') or '')[:150])
        for i, im in enumerate(imgs):
            url = im.get('image_url', {}).get('url', '')
            if url.startswith('data:'):
                ext = 'png' if 'png' in url[:30] else 'jpg'
                open(f'images/gen/out/{name}_{i+1}.{ext}', 'wb').write(base64.b64decode(url.split(',', 1)[1]))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(cfg.get('par',6)) as ex: list(ex.map(run, cfg['jobs']))
