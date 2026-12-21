"""Backend-only command line. No frontend or background auto-start."""
import argparse
import json
import time

from bridge.runtime import ROOT, bootstrap


def main():
    parser = argparse.ArgumentParser(description='JARVIS OpenJarvis backend')
    sub = parser.add_subparsers(dest='command',required=True)
    ask = sub.add_parser('ask')
    ask.add_argument('prompt')
    ask.add_argument('--private',action='store_true',default=None)
    ask.add_argument('--agent',default='auto')
    ask.add_argument('--model',default=None)
    ask.add_argument('--session',default=None)
    sub.add_parser('models')
    sub.add_parser('diagnostics')
    sub.add_parser('serve').add_argument('--paused',action='store_true',
                                         help='Keep emergency stop engaged through a service restart')
    args = parser.parse_args()
    bootstrap()
    if args.command=='models':
        from extensions.engines.model_registry import inventory
        print(json.dumps(inventory(),indent=2))
        return 0
    if args.command=='diagnostics':
        from bridge.diagnostics import diagnostics
        print(json.dumps(diagnostics(),indent=2))
        return 0
    if args.command=='serve':
        from bridge.api import serve
        serve(start_paused=args.paused)
        return 0
    from bridge.settings import load_settings
    from extensions.agents.manager import TaskManager
    from extensions.security.execution import single_instance
    settings = load_settings()
    with single_instance(ROOT/'data/backend.lock'):
        manager = TaskManager(settings=settings)
        try:
            task = manager.submit(dict(prompt=args.prompt,agent=args.agent,
                                       private=settings.default_private if args.private is None else args.private,
                                       selected_model=args.model,session_id=args.session))
            while True:
                task = manager.store.task(task['id'])
                if task['state'] in ('completed','failed','cancelled'): break
                time.sleep(.1)
            print(json.dumps({k:task[k] for k in ('id','session_id','state','result','error')},ensure_ascii=True,indent=2))
            return 0 if task['state']=='completed' else 1
        except KeyboardInterrupt:
            manager.emergency_stop()
            return 130
        finally: manager.close()


if __name__ == '__main__':
    raise SystemExit(main())
