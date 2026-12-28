"""Navigate the exported HTML files themselves in offline Firefox."""
from offline import observe,evidence_args,signal
if __name__=='__main__':
    signal.alarm(1200)
    observe(*evidence_args(),firefox=True)
