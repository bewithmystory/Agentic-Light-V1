"""Console helper frozen with Python and pyserial; hooks never launch GUI."""
import sys,json
import native_core as n
def main():
    cmd=sys.argv[1] if len(sys.argv)>1 else 'status'
    if cmd=='hook':
        # Match hooks.py's original positional entry without exposing private data.
        sys.argv=[sys.argv[0]]+sys.argv[2:];n.hooks.main();return
    if cmd=='daemon':n.bridge.serve(json.loads(n.CONFIG.read_text()));return
    if cmd=='status':print(json.dumps(n.status()));return
    if cmd=='stop':n.stop();return
    raise SystemExit('Unknown runtime command')
if __name__=='__main__':main()
