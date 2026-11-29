#!/usr/bin/env python3
"""Interactive synthetic-only MVP. Ctrl-C closes both local HTTP services."""
import argparse
from pathlib import Path
from gateway import State,gateway_server,model_http,serve_thread
from model_service import RealModel,model_server,restrict_python_network

def main():
    p=argparse.ArgumentParser();p.add_argument('model_dir',type=Path);p.add_argument('--port',type=int,default=8765);a=p.parse_args()
    restrict_python_network();engine=RealModel(a.model_dir);model=model_server(engine);serve_thread(model)
    gateway=gateway_server(State(),lambda prompt:model_http(model.server_port,prompt),a.port)
    print(f'SYNTHETIC ONLY: gateway http://127.0.0.1:{gateway.server_port}/query; model port {model.server_port}. Fixture headers are not authentication. Ctrl-C to stop.',flush=True)
    try:gateway.serve_forever()
    except KeyboardInterrupt:pass
    finally:gateway.server_close();model.shutdown();model.server_close()

if __name__=='__main__':main()
