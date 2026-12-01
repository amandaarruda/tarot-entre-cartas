#!/usr/bin/env python3
"""Servidor local para Entre cartas. Ollama acessível somente pela máquina."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json, random, time, urllib.request, urllib.error, os
ROOT=os.path.dirname(os.path.abspath(__file__)); MODEL='qwen3:4b-instruct'
CARDS=json.load(open(os.path.join(ROOT,'cards.json'),encoding='utf-8'))
POSITIONS=['onde você está','o que pede atenção','um movimento possível']
def ollama(messages,max_tokens=180):
 body=json.dumps({'model':MODEL,'messages':messages,'stream':False,'options':{'temperature':0.55,'num_predict':max_tokens}}).encode()
 req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=body,headers={'Content-Type':'application/json'})
 start=time.perf_counter()
 with urllib.request.urlopen(req,timeout=300) as r:data=json.loads(r.read())
 return data['message']['content'].replace('/no_think','').strip(),round(time.perf_counter()-start,2),data.get('prompt_eval_count'),data.get('eval_count')
class Handler(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=ROOT,**kw)
 def do_GET(self):
  if self.path=='/api/health':return self.send_json(200,{'ok':True,'model':MODEL})
  if self.path=='/cards.json':return self.send_json(200,CARDS)
  return super().do_GET()
 def do_POST(self):
  try:
   d=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0')))); cards=[next(c for c in CARDS if c['id']==cid) for cid in d.get('cards',[])]
   if len(cards)!=3 or len(set(c['id'] for c in cards))!=3:return self.send_json(400,{'error':'Escolha três cartas diferentes.'})
   if self.path=='/api/reading':
    lines='\n'.join(f"{p}: {c['name']} ({c['meaning']})" for p,c in zip(POSITIONS,cards))
    messages=[{'role':'system','content':'/no_think Você é uma leitora cuidadosa do tarot Rider–Waite–Smith. Faça uma leitura inicial e aberta das três cartas nas posições indicadas, sem conhecer pergunta ou situação da pessoa. Explique os símbolos e como as cartas formam uma narrativa. Apresente possibilidades para reflexão, sem prever acontecimentos como fatos. Português brasileiro, tom acolhedor, até 150 palavras. Termine com um convite curto para a pessoa dizer o que ressoou ou perguntar sobre algum ponto.'},{'role':'user','content':'Tiragem escolhida pela pessoa, da esquerda para a direita:\n'+lines+'\n\nFaça a interpretação inicial sem pedir uma pergunta primeiro.'}]
    answer,seconds,prompt_tokens,out_tokens=ollama(messages,170)
    return self.send_json(200,{'cards':cards,'positions':POSITIONS,'reading':answer,'seconds':seconds,'model':MODEL,'prompt_tokens':prompt_tokens,'completion_tokens':out_tokens,'timestamp':time.strftime('%Y-%m-%dT%H:%M:%S%z')})
   if self.path=='/api/followup':
    question=d.get('question','').strip()
    if not question or len(question)>600:return self.send_json(400,{'error':'Escreva uma pergunta de até 600 caracteres.'})
    initial=d.get('reading','')[:5000];prev=d.get('history',[])[-8:]
    messages=[{'role':'system','content':'/no_think Você é uma leitora de tarot simbólica. Responda a pergunta de aprofundamento com base na tiragem e na interpretação inicial fornecida. Não sorteie cartas novas nem faça previsões como fatos. Ajude a pessoa a explorar os símbolos e conectá-los à própria experiência; não dê ordens nem conselhos profissionais. Português brasileiro, até 120 palavras.'},{'role':'user','content':f"Cartas da tiragem: {', '.join(c['name'] for c in cards)}. Interpretação inicial: {initial}"}]
    for item in prev:
     if item.get('role') in ('user','assistant'):messages.append({'role':item['role'],'content':str(item.get('content',''))[:1500]})
    messages.append({'role':'user','content':question})
    answer,seconds,prompt_tokens,out_tokens=ollama(messages,140)
    return self.send_json(200,{'answer':answer,'seconds':seconds,'model':MODEL,'prompt_tokens':prompt_tokens,'completion_tokens':out_tokens})
   return self.send_json(404,{'error':'Não encontrado.'})
  except urllib.error.URLError:return self.send_json(503,{'error':f'O Ollama não respondeu. Confirme se está ativo e se {MODEL} está instalado.'})
  except Exception as e:return self.send_json(500,{'error':str(e)})
 def send_json(self,status,obj):
  data=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,fmt,*args):print(self.log_date_time_string(),fmt%args,flush=True)
if __name__=='__main__':
 os.chdir(ROOT);print('Entre cartas em http://127.0.0.1:8765 — use Ctrl+C para encerrar',flush=True);ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
