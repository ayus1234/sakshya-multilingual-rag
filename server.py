"""Loopback-only research demo. Start with python server.py --model for inference."""
import json, sys, re
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
from dataclasses import asdict
from functools import partial
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'src'))
from pipeline import Passage, run
from local_adapter import LocalAdapter

docs = json.loads((root/'dist/docs.js').read_text(encoding='utf8').split('=',1)[1])
corpus = [Passage(f'{lang}:{i%240}', lang, text) for i,(lang,title,text,_) in enumerate(docs)]
adapter = None

def answer(q, mode, model):
    language = 'hi' if re.search('[\u0900-\u097f]', q) else 'en'
    result = run(q, language, corpus, mode, model.retrieve, model.generate,
                 model.assess, model.verify, k=5)
    return dict(asdict(result), evidence=[p.text for p in corpus if p.id in result.citations])

class Handler(SimpleHTTPRequestHandler):
    def respond(self, data, status=200):
        body=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/api/status':
            return self.respond({'ready':adapter is not None})
        super().do_GET()

    def do_POST(self):
        if self.path!='/api/ask' or self.headers.get('Content-Type')!='application/json':
            return self.respond({'error':'Expected a JSON question.'},400)
        if not adapter:
            return self.respond({'error':'Start the server with --model.'},503)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=8192:
                raise ValueError()
            data=json.loads(self.rfile.read(n))
            q=data['q'].strip()
            if not 0<len(q)<=400 or data['mode'] not in ('llm','rag','multilingual','evidence'):
                raise ValueError()
        except (ValueError,TypeError,KeyError,AttributeError):
            return self.respond({'error':'Invalid question or mode.'},400)
        try:
            result=answer(q,data['mode'],adapter)
        except Exception as exc:
            return self.respond({'error':f'Inference failed ({type(exc).__name__}).'},502)
        self.respond(result)

if __name__=='__main__':
    if '--model' in sys.argv:
        adapter=LocalAdapter('Qwen/Qwen2.5-1.5B-Instruct')
    HTTPServer(('127.0.0.1',8080),partial(Handler,directory=str(root/'dist'))).serve_forever()
