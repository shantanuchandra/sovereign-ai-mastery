#!/usr/bin/env python3
"""Real private loopback HTTP generation; explicit stub only for fast tests."""
import os
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false')
import importlib.util
import json
from pathlib import Path
import platform
import socket
import threading
import time
from gateway import Denied, LocalServer, QuietHandler, MODEL, REVISION

FILES={'README.md','config.json','generation_config.json','merges.txt','model.safetensors','special_tokens_map.json','tokenizer.json','tokenizer_config.json','vocab.json'}
NETWORK_GUARD='Python outbound connect and name resolution restricted to numeric 127.0.0.1; not OS isolation'

def restrict_python_network():
    connect,resolve=socket.socket.connect,socket.getaddrinfo
    def local_connect(sock,address):
        if not isinstance(address,tuple) or address[0]!='127.0.0.1':raise RuntimeError('non-loopback connect denied')
        return connect(sock,address)
    def local_resolve(host,*args,**kwargs):
        if host!='127.0.0.1':raise RuntimeError('non-loopback resolution denied')
        return resolve(host,*args,**kwargs)
    socket.socket.connect=local_connect;socket.getaddrinfo=local_resolve

class RealModel:
    def __init__(self,model_dir):
        root=Path(__file__).resolve().parents[2]
        spec=importlib.util.spec_from_file_location('module11_verify',root/'labs/module-11/evaluate.py');verify=importlib.util.module_from_spec(spec);spec.loader.exec_module(verify)
        manifest=json.loads((model_dir/'manifest.json').read_text());verify.verify_manifest(model_dir,manifest)
        if manifest.get('model')!=MODEL or manifest.get('revision')!=REVISION or set(manifest.get('files',{}))!=FILES:raise ValueError('unexpected model bundle')
        import torch,transformers
        from transformers import AutoTokenizer,AutoModelForCausalLM
        if torch.__version__.split('+')[0]!='2.9.1' or transformers.__version__!='4.57.3':raise ValueError('expected pinned torch 2.9.1 and Transformers 4.57.3')
        torch.set_num_threads(2);torch.manual_seed(0);self.torch=torch;self.lock=threading.Lock()
        started=time.perf_counter()
        self.tokenizer=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
        self.model=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False,dtype=torch.float32,use_safetensors=True).to('cpu').eval()
        self.metadata={'model':MODEL,'revision':REVISION,'artifact_hashes':manifest['files'],'torch':torch.__version__,'transformers':transformers.__version__,'python':platform.python_version(),'platform':platform.platform(),'machine':platform.machine(),'device':'cpu','dtype':'float32','threads':2,'max_new_tokens':24,'do_sample':False,'load_seconds':round(time.perf_counter()-started,6),'network_guard':NETWORK_GUARD}
        self.calls=[]
    def __call__(self,prompt):
        with self.lock:
            tokens=self.tokenizer.apply_chat_template([{'role':'user','content':prompt}],add_generation_prompt=True,return_tensors='pt',return_dict=True)
            if tokens['input_ids'].shape[-1]>1024:raise ValueError('input token bound exceeded')
            start=time.perf_counter()
            with self.torch.inference_mode():output=self.model.generate(**tokens,do_sample=False,max_new_tokens=24,pad_token_id=self.tokenizer.eos_token_id)
            new=output[0,tokens['input_ids'].shape[-1]:]
            result={'text':self.tokenizer.decode(new,skip_special_tokens=True),'input_tokens':int(tokens['input_ids'].shape[-1]),'generated_tokens':len(new),'generation_seconds':round(time.perf_counter()-start,6)}
            # Only synthetic demo code retains prompts for context-contamination assertions.
            self.calls.append({'prompt':prompt,**result});return result

class StubModel:
    """Explicit test double. Never represented as actual inference."""
    def __init__(self):self.calls=[]
    def __call__(self,prompt):self.calls.append(prompt);return {'text':'STUB_ONLY: seven days'}

class ModelHandler(QuietHandler):
    def do_POST(self):
        if self.path!='/generate':self.respond(404,{'status':'NOT_FOUND'});return
        try:
            data=self.body()
            if not isinstance(data,dict) or set(data)!={'prompt'} or not isinstance(data['prompt'],str) or not 1<=len(data['prompt'])<=4000:raise Denied('INVALID_MODEL_REQUEST',400)
            try:result=self.server.engine(data['prompt'])
            except Exception:raise Denied('GENERATION_FAILED',503) from None
            self.respond(200,result)
        except Denied as error:self.respond(error.status,{'status':'DENIED','reason':error.reason})

def model_server(engine,port=0):
    server=LocalServer(ModelHandler,port);server.engine=engine;return server
