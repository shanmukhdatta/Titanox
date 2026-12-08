import argparse

from .api import create_app, default_db


def main():
    p=argparse.ArgumentParser(prog="python -m titanox",description="Local-only Titanox workspace")
    p.add_argument("--port",type=int,default=8765)
    p.add_argument("--db",default=str(default_db()))
    p.add_argument("--ollama-model",help="Opt in to an already-installed local Ollama model; suggestions never authorize decisions.")
    args=p.parse_args()
    if not 1024<=args.port<=65535:
        p.error("Port must be 1024–65535.")
    if args.ollama_model:
        from .neural import MODEL
        m=args.ollama_model
        if not MODEL.fullmatch(m) or "://" in m or "//" in m or "cloud" in m.lower():
            p.error("Specify a local model identifier, not a URL or cloud model.")
    import uvicorn
    uvicorn.run(create_app(args.db,args.ollama_model),host="127.0.0.1",port=args.port,proxy_headers=False)


if __name__=="__main__":
    main()
