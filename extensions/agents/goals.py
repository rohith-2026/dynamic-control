"""Match each interpreted Windows action to a user clause before dispatch."""
import re

# Literal quoted strings (including dictation and Windows paths) stay opaque.
BOUNDARY=re.compile(r'''(?ix)"[^"]*"|“[^”]*”|(?<!\w)'[^']*'(?!\w)|
    (?P<join>,?\s+(?:(?:and\s+)?then\s+|and\s+
    (?=(?:please\s+)?(?:open|launch|bring|start|show|take|find|navigate|highlight|move|observe|
    run|click|tap|scroll|switch|focus|calculate|check|change|set|adjust|create|play|lower|raise|
    search|google|inspect|activate|dial|call|turn|type|write|select|choose|press|close|send|delete|fill)\b)))''')


def clauses(text):
    start=0
    parts=[]
    for match in BOUNDARY.finditer(text):
        if match.group('join'):
            parts.append(text[start:match.start()].strip())
            start=match.end()
    return parts+[text[start:].strip()]


def expected(prompt):
    from extensions.agents.companion import decide
    steps=[]
    for part in clauses(prompt):
        part=re.sub(r'(?i)^(?:bring up|pull up|fire up|launch|open|start) (?:my |the )?', 'open ',part)
        part=re.sub(r'(?i)^open (?:adding machine|calc)$','open Calculator',part)
        part=re.sub(r'(?i)^show (?:my |the )?(cpu|ram)(?: usage)?$',r'check \1 usage',part)
        parsed=decide(part)
        if not parsed:return None
        steps.extend(parsed)
    return steps


def key(step):
    kind,arg=step
    if kind=='app':
        app=arg.casefold().strip()
        return kind,'vs code' if app in ('vscode','visual studio code') else app
    if kind=='volume':return kind,int(arg)
    return kind,arg


def covers(prompt,steps):
    """Unrecognized clauses cannot implicitly authorize even a valid tool."""
    requested=expected(prompt)
    if requested:
        return list(map(key,steps))==list(map(key,requested))
    return False


def unresolved(results):
    """Only a later successful read of the same target can clear a failed read."""
    failed=[]
    for result in results:
        retry=(getattr(result,'metadata',None) or {}).get('retry_key')
        if result.success:
            if retry:
                failed=[r for r in failed if (getattr(r,'metadata',None) or {}).get('retry_key')!=retry]
        else:failed.append(result)
    return failed
