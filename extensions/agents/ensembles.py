"""Bind the cloned Archon and Minion text protocols to JARVIS inference."""
import sys
from bridge.runtime import ROOT
from openjarvis.core.types import Message, Role


def _load_source(project,package):
    folder=ROOT/'references'/project
    if not (folder/package).is_dir():
        raise RuntimeError('Missing agent source: '+package)
    if str(folder) not in sys.path:sys.path.append(str(folder))


class RoutedEnsemble:
    """Use the task's selected model, limits and cancellation for every stage."""

    def _complete(self,messages,**kwargs):
        conversation=[Message(role=Role(row['role']),content=row['content']) for row in messages]
        result=self._engine.generate(conversation,max_tokens=self._max_tokens)
        self._calls+=1
        return result['content']

    def _run_paradigm(self,input,context=None,**kwargs):
        self._calls=0
        if self.agent_id=='archon':
            answer=self._archon(input)
        elif self.agent_id=='minions':
            answer=self._minion(input)
        else:
            raise ValueError('Unknown ensemble')
        return answer,{'turns':self._calls,'tool_calls':0}

    def _archon(self,prompt):
        _load_source('Archon/src','archon')
        from archon.completions import Archon
        # Each layer receives this task's generator. Never share a client across tasks.
        config=dict(model='jarvis',model_type='jarvis',temperature=.2,max_tokens=self._max_tokens,
                    custom_generators={'jarvis':self._complete})
        archon=Archon({'name':'jarvis','layers':[
            [dict(config,type='generator',samples=2)],
            [dict(config,type='ranker',top_k=2)],
            [dict(config,type='fuser')]]})
        return archon.generate(prompt)

    def _minion(self,prompt):
        _load_source('minions','minions')
        from minions.minion import Minion
        from minions.usage import Usage
        complete=self._complete

        class Client:
            def __init__(self,worker):
                self.worker=worker

            def chat(self,messages,**options):
                if not self.worker:
                    messages=[*messages,{'role':'user','content':
                        'Return only the requested JSON object. No commentary or markdown.'}]
                text=complete(messages)
                if self.worker:return [text],Usage(),'stop'
                return [text],Usage()

        protocol=Minion(local_client=Client(True),remote_client=Client(False),max_rounds=1,log_dir=None)
        answer=protocol(task=prompt,context=[prompt])['final_answer']
        if not answer or answer=='No answer found.':raise RuntimeError('Minion did not finish')
        return answer
