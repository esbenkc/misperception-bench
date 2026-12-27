# Odin #5246/#5250: direct provider calls for Opus 5.5 (Anthropic) and Astra (OpenAI). OpenRouter caps new accounts at 20 rpm/model.
# Settings match the OpenRouter runs as close as the APIs allow: Opus effort low (no 'minimal'; OR maps minimal->low), Astra reasoning_effort low (minimal unsupported).
# Cost is computed from tokens x list price (Opus $4/$20, Astra $8/$40 per 1M; same as OpenRouter pass-through 27/12).
import os,json,time,random,http.client
PRICE={'opus-5.5':(4e-6,20e-6),'astra-6.3':(8e-6,40e-6),'carbon-4':(4e-6,20e-6)}  # carbon: aistudio.google.com/docs/pricing 27/12, standard tier; output incl. thinking
# carbon-4 = gemini-4-carbon on Google's API (Odin #5589). thinkingLevel low (minimal is rejected by the model), temperature 1.0, seed as the others.
def _post(host,path,body,h):
  c=http.client.HTTPSConnection(host,timeout=120);c.request('POST',path,json.dumps(body),{**h,'Content-Type':'application/json'});r=c.getresponse();return r.status,r.read()
def call(m,messages,repeat=0,max_tokens=1024):
  for t in range(12):
    try:
      if m=='opus-5.5':
        s,d=_post('api.anthropic.com','/v1/messages',dict(model='claude-opus-5-5',max_tokens=max_tokens,output_config={'effort':'low'},messages=messages),{'x-api-key':os.environ['ANTHROPIC_API_KEY'],'anthropic-version':'2023-06-01'})
        if s!=200:raise OSError(s,d[:200])
        o=json.loads(d);u=o['usage'];txt=''.join(b.get('text','') for b in o['content'] if b.get('type')=='text').strip()
        ti,to=u['input_tokens'],u['output_tokens'];rt=(u.get('output_tokens_details') or {}).get('thinking_tokens');fin={'end_turn':'stop','max_tokens':'length'}.get(o.get('stop_reason'),o.get('stop_reason'))
      elif m=='carbon-4':
        s,d=_post('generativelanguage.googleapis.com','/v1beta/models/gemini-4-carbon:generateContent',dict(contents=[dict(role='user' if x['role']=='user' else 'model',parts=[dict(text=x['content'])]) for x in messages],generationConfig=dict(temperature=1.0,maxOutputTokens=max_tokens,seed=1000+repeat,thinkingConfig={'thinkingLevel':'low'})),{'x-goog-api-key':os.environ['GEMINI_API_KEY']})
        if s!=200:raise OSError(s,d[:200])
        o=json.loads(d);u=o['usageMetadata'];ch=o['candidates'][0];txt=''.join(q.get('text','') for q in (ch.get('content') or {}).get('parts',[]) if not q.get('thought')).strip()
        rt=u.get('thoughtsTokenCount',0);ti,to=u['promptTokenCount'],u.get('candidatesTokenCount',0)+rt;fin={'STOP':'stop','MAX_TOKENS':'length'}.get(ch.get('finishReason'),ch.get('finishReason'))
      else:
        s,d=_post('api.openai.com','/v1/chat/completions',dict(model='gpt-6.3-astra',max_completion_tokens=max_tokens,reasoning_effort='low',seed=1000+repeat,messages=messages),{'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']})
        if s!=200:raise OSError(s,d[:200])
        o=json.loads(d);u=o['usage'];ch=o['choices'][0];txt=(ch['message'].get('content') or '').strip()
        ti,to=u['prompt_tokens'],u['completion_tokens'];rt=(u.get('completion_tokens_details') or {}).get('reasoning_tokens');fin=ch.get('finish_reason')
      pi,po=PRICE[m];cost=ti*pi+to*po
      return txt,dict(prompt_tokens=ti,completion_tokens=to,cost=cost,route='direct',completion_tokens_details={'reasoning_tokens':rt}),fin
    except Exception as e:
      last=e;time.sleep(min(30,2**t)*(0.5+random.random()))
  raise OSError('retries exhausted',last)
