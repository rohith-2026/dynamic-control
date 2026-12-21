"""Bounded local session/task persistence, separate from the inference database."""
from contextlib import contextmanager
from collections import OrderedDict
from threading import Lock
import hashlib
import json
import math
import re
from pathlib import Path
import sqlite3
import time
import uuid

from bridge.runtime import ROOT, component

EMBEDDING_MODEL='nomic-embed-text:latest'
EMBEDDING_DIMENSIONS=768


class Store:
    def __init__(self, path=None):
        self._vectors=OrderedDict()
        self._vector_lock=Lock()
        self.path = Path(path or ROOT / 'data' / 'assistant.db')
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.executescript((ROOT / 'migrations' / '001_backend.sql').read_text())

            db.executescript((ROOT / 'migrations' / '004_skills.sql').read_text())
            db.executescript((ROOT / 'migrations' / '005_task_progress.sql').read_text())

    @contextmanager
    def activity(self):
        memory=component('mem0/mem0/memory/storage.py').SQLiteManager(str(self.path.with_suffix('.activity.db')))
        try:yield memory
        finally:memory.close()

    def record_activity(self,session,agent,state):
        with self.activity() as memory:
            memory.save_messages([{'role':'assistant','name':agent,'content':state}],session)

    def recent_activity(self,session):
        with self.activity() as memory:
            return memory.get_last_messages(session,limit=5)

    def switches(self):
        with self.connect() as db:
            return {r['name']:bool(r['enabled']) for r in db.execute('SELECT * FROM skill_settings')}

    def switch(self,name,enabled):
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO skill_settings VALUES (?,?,?)',(name,int(enabled),time.time()))
        self.event(None,{'type':'skill.changed','tool':name,'enabled':enabled})

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        try:
            with db: yield db
        finally: db.close()

    def new_task(self, request):
        data = dict(request)
        task_id = uuid.uuid4().hex
        session_id = data.get('session_id') or uuid.uuid4().hex
        with self.connect() as db:
            db.execute('INSERT OR IGNORE INTO sessions VALUES (?,?,?)',(session_id,int(data['private']),time.time()))
            if data['private']: db.execute('UPDATE sessions SET private=1 WHERE id=?',(session_id,))
            data['private'] = bool(db.execute('SELECT private FROM sessions WHERE id=?',(session_id,)).fetchone()[0])
            data['session_id'] = session_id
            db.execute('INSERT INTO tasks(id,session_id,description,state,request,created_at) VALUES (?,?,?,?,?,?)',
                       (task_id,session_id,data['prompt'],'pending',json.dumps(data),time.time()))
        return self.task(task_id)

    def task(self, task_id):
        with self.connect() as db:
            row = db.execute('SELECT * FROM tasks WHERE id=?',(task_id,)).fetchone()
            return dict(row) if row else None

    def tasks(self):
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM tasks ORDER BY created_at DESC LIMIT 100')]

    def task_overview(self):
        with self.connect() as db:
            db.execute('BEGIN')
            counts=dict(db.execute('SELECT state,COUNT(*) FROM tasks GROUP BY state'))
            rows=db.execute("""SELECT tasks.*,p.total AS step_count,p.completed AS steps_done,p.uncertain AS uncertain_step
                FROM tasks LEFT JOIN task_progress p ON tasks.id=p.task_id
                WHERE state IN ('pending','planning','running') OR (p.task_id IS NOT NULL AND state IN ('failed','cancelled'))
                OR id IN (SELECT id FROM tasks ORDER BY created_at DESC LIMIT 100)
                ORDER BY created_at DESC""")
            return counts,[dict(row) for row in rows]

    def checkpoint(self,task_id,fingerprint,total,outputs,uncertain=False):
        with self.connect() as db:
            db.execute("""INSERT INTO task_progress VALUES(?,?,?,?,?,?)
                ON CONFLICT(task_id) DO UPDATE SET completed=excluded.completed,
                uncertain=excluded.uncertain,outputs=excluded.outputs""",
                (task_id,fingerprint,total,len(outputs),int(uncertain),json.dumps(outputs)))

    def progress(self,task_id):
        with self.connect() as db:
            row=db.execute('SELECT * FROM task_progress WHERE task_id=?',(task_id,)).fetchone()
            return dict(row) if row else None

    def resume_task(self,task_id,fingerprint):
        with self.connect() as db:
            changed=db.execute("""UPDATE tasks SET state='pending',error=NULL,completed_at=NULL,started_at=NULL
                WHERE id=? AND state IN ('failed','cancelled') AND EXISTS (
                  SELECT 1 FROM task_progress WHERE task_id=? AND plan_hash=? AND uncertain=0 AND completed<total)""",
                (task_id,task_id,fingerprint))
            if changed.rowcount!=1:raise RuntimeError('No safe continuation is available.')
        return self.task(task_id)

    def state(self, task_id, state, result=None, error=None):
        now = time.time()
        with self.connect() as db:
            db.execute('UPDATE tasks SET state=?, result=?, error=?, started_at=CASE WHEN ?="running" THEN COALESCE(started_at,?) ELSE started_at END, completed_at=CASE WHEN ? IN ("completed","failed","cancelled") THEN ? ELSE completed_at END WHERE id=?',
                       (state,result,error,state,now,state,now,task_id))

    def event(self, task_id, event):
        with self.connect() as db:
            db.execute('INSERT INTO events(task_id,type,payload,created_at) VALUES (?,?,?,?)',
                       (task_id,event['type'],json.dumps(event,allow_nan=False),time.time()))
            # Also bound event volume within the retention window.
            db.execute('DELETE FROM events WHERE id IN (SELECT id FROM events ORDER BY id DESC LIMIT -1 OFFSET 5000)')

    def recent_event_cursor(self):
        with self.connect() as db:
            row=db.execute('SELECT id FROM events ORDER BY id DESC LIMIT 1 OFFSET 60').fetchone()
            return row[0] if row else 0

    def events(self, after=0):
        with self.connect() as db:
            return [dict(r) for r in db.execute('SELECT * FROM events WHERE id>? ORDER BY id LIMIT 100',(after,))]

    def history(self, session_id, limit):
        with self.connect() as db:
            return [dict(r) for r in reversed(db.execute('SELECT role,content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT ?',
                                                        (session_id,limit)).fetchall())]

    def exchange(self, session_id, user, assistant):
        with self.connect() as db:
            db.executemany('INSERT INTO messages(session_id,role,content,created_at) VALUES (?,?,?,?)',
                           [(session_id,'user',user,time.time()),(session_id,'assistant',assistant,time.time())])
            db.execute('DELETE FROM messages WHERE id IN (SELECT id FROM messages WHERE session_id=? ORDER BY id DESC LIMIT -1 OFFSET 200)',(session_id,))

    def remember(self,text,private):
        text=text.strip()
        if not re.fullmatch(r'(?:remember (?:that )?|i prefer |my preferred |please call me |our decision is |we decided (?:to |that )).{2,240}',text,re.I):
            return False
        if re.search(r'password|passcode|secret|token|api[ _-]?key|credit card|\d{6,}|https?://',text,re.I):
            return False
        with self.connect() as db:
            db.execute('INSERT INTO preferences(content,private,updated_at) VALUES (?,?,?) '
                       'ON CONFLICT(content,private) DO UPDATE SET updated_at=excluded.updated_at',
                       (text,int(private),time.time()))
        return True

    def preferences(self,private=True,limit=100):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                'SELECT id,content,private FROM preferences WHERE private<=? ORDER BY updated_at DESC LIMIT ?',
                (int(private),limit))]

    def forget(self,entry_id):
        with self.connect() as db:
            return db.execute('DELETE FROM preferences WHERE id=?',(entry_id,)).rowcount>0

    def recover(self):
        with self.connect() as db:
            # A crash after the last verified action can precede the final task write.
            for row in db.execute("""SELECT id,outputs FROM tasks JOIN task_progress ON id=task_id
                    WHERE state IN ('pending','planning','running') AND uncertain=0 AND completed=total""").fetchall():
                db.execute("UPDATE tasks SET state='completed',result=?,completed_at=? WHERE id=?",
                           (' '.join(json.loads(row['outputs'])),time.time(),row['id']))
            db.execute('UPDATE tasks SET state="failed",error="Backend restarted; resubmit explicitly",completed_at=? WHERE state IN ("pending","planning","running")',(time.time(),))
            db.execute("""UPDATE tasks SET error='Interrupted. Check the last action before retrying.'
                WHERE state='failed' AND error LIKE 'Backend restarted%' AND id IN
                (SELECT task_id FROM task_progress WHERE uncertain=1)""")
            db.execute("""UPDATE tasks SET error='Interrupted. Resume from the last verified step.'
                WHERE state='failed' AND error LIKE 'Backend restarted%' AND id IN
                (SELECT task_id FROM task_progress WHERE uncertain=0 AND completed<total)""")

    def prune(self, days):
        cutoff = time.time()-days*86400
        try:
            with self.activity() as memory, memory.connection as activity:
                activity.execute("DELETE FROM messages WHERE julianday(created_at)<julianday(?,'unixepoch')",(cutoff,))
        except (OSError,ValueError,sqlite3.Error):pass
        with self.connect() as db:
            db.execute('DELETE FROM events WHERE created_at<?',(cutoff,))
            db.execute('DELETE FROM messages WHERE created_at<?',(cutoff,))
            db.execute('DELETE FROM tasks WHERE completed_at<?',(cutoff,))

    def index_document(self, name, content):
        name = Path(name).name[:180]
        content = content.replace('\x00','').strip()
        encoded = content.encode('utf-8')
        if not name or not content: raise ValueError('A file name and non-empty text are required')
        if len(encoded)>256_000: raise ValueError('Each document is limited to 256 KB of text')
        digest = hashlib.sha256(encoded).hexdigest()
        with self.connect() as db:
            current = db.execute('SELECT id FROM knowledge_documents WHERE digest=?',(digest,)).fetchone()
            if current:
                db.execute('UPDATE knowledge_documents SET name=? WHERE id=?',(name,current['id']))
                return {'id':current['id'],'name':name,'duplicate':True}
            total = db.execute('SELECT COALESCE(SUM(byte_count),0) AS bytes FROM knowledge_documents').fetchone()['bytes']
            if total+len(encoded)>20*1024*1024: raise ValueError('Local knowledge storage is limited to 20 MB')
        words=content.split()
        chunks=[]
        offset=0
        while offset<len(words):
            chunks.append(' '.join(words[offset:offset+400]))
            if offset+400>=len(words): break
            offset+=350
        vectors=self._embed(chunks,'search_document: ')
        now = time.time()
        with self.connect() as db:
            current = db.execute('SELECT id FROM knowledge_documents WHERE digest=?',(digest,)).fetchone()
            if current:
                db.execute('UPDATE knowledge_documents SET name=? WHERE id=?',(name,current['id']))
                return {'id':current['id'],'name':name,'duplicate':True}
            total = db.execute('SELECT COALESCE(SUM(byte_count),0) AS bytes FROM knowledge_documents').fetchone()['bytes']
            if total+len(encoded)>20*1024*1024: raise ValueError('Local knowledge storage is limited to 20 MB')
            cursor = db.execute('INSERT INTO knowledge_documents(name,digest,byte_count,created_at) VALUES (?,?,?,?)',
                                (name,digest,len(encoded),now))
            doc_id = cursor.lastrowid
            for index,chunk in enumerate(chunks):
                cursor=db.execute('INSERT INTO knowledge_chunks(document_id,title,content) VALUES (?,?,?)',
                                  (str(doc_id),name,chunk))
                if vectors and index<len(vectors):
                    db.execute('INSERT INTO knowledge_vectors(chunk_id,model,dimensions,embedding) VALUES (?,?,?,?)',
                               (cursor.lastrowid,EMBEDDING_MODEL,EMBEDDING_DIMENSIONS,vectors[index]))
        return {'id':doc_id,'name':name,'duplicate':False,'chunks':len(chunks),
                'semantic_indexed':bool(vectors)}

    def list_documents(self):
        with self.connect() as db:
            return [dict(row) for row in db.execute(
                'SELECT id,name,byte_count,created_at FROM knowledge_documents ORDER BY created_at DESC')]

    def delete_document(self, doc_id):
        with self.connect() as db:
            ids=[row['rowid'] for row in db.execute('SELECT rowid FROM knowledge_chunks WHERE document_id=?',(str(doc_id),))]
            db.executemany('DELETE FROM knowledge_vectors WHERE chunk_id=?',[(row_id,) for row_id in ids])
            db.execute('DELETE FROM knowledge_chunks WHERE document_id=?',(str(doc_id),))
            return db.execute('DELETE FROM knowledge_documents WHERE id=?',(doc_id,)).rowcount>0

    @staticmethod
    def references_documents(query):
        return bool(re.search(r'\b(documents?|documentation|docs|files?|knowledge base|index(?:ed)?|manual|notes|pdf|docx|md|txt)\b',query,re.I))

    def search_knowledge(self, query, limit=5, *, automatic=False):
        terms = re.findall(r'[\w-]{2,}',query.lower())
        if automatic:
            skip = set('the an is am are does do what where how why can you your and or if to in on from for my me with of this that about tell give show please list which it have has when use using would could should return just result answer'.split())
            terms = list(dict.fromkeys(t for t in terms if t not in skip))
        terms = terms[:12]
        if not terms: return []
        match = ' OR '.join('"'+term.replace('"','')+'"' for term in terms)
        with self.connect() as db:
            if not db.execute('SELECT 1 FROM knowledge_documents LIMIT 1').fetchone():return []
            try:
                lexical=db.execute('SELECT rowid,document_id,title,content,bm25(knowledge_chunks) AS rank '
                    'FROM knowledge_chunks WHERE knowledge_chunks MATCH ? ORDER BY rank LIMIT 12',
                    (match,)).fetchall()
            except Exception:
                lexical=[]
            scores={}
            explicit = self.references_documents(query)
            if automatic and not lexical and not explicit:return []
            has_vectors=db.execute('SELECT 1 FROM knowledge_vectors WHERE model=? LIMIT 1',(EMBEDDING_MODEL,)).fetchone()
            for rank,row in enumerate(lexical,1):
                boost=0
                if automatic:
                    title=set(re.findall(r'[a-z0-9]{2,}',Path(row['title']).stem.lower()))
                    words=title|set(re.findall(r'[\w-]{2,}',row['content'].lower()))
                    hits=words.intersection(terms)
                    if not hits or (not explicit and len(hits)<min(2,len(terms))):continue
                    boost=.04*len(title.intersection(terms))+.006*len(hits)
                scores[row['rowid']]=1/(60+rank)+boost
            # Reject weak automatic keyword matches before loading the embedding model.
            query_vector=self._query_vector(query) if has_vectors and (scores or explicit or not automatic) else None
            if query_vector:
                try: vector=self._semantic_matches(db,query_vector[0],max(1,min(int(limit),8)))
                except (ImportError,ValueError):vector=[]
                for rank,(row_id,similarity) in enumerate(vector,1):
                    if row_id not in scores and similarity < (.55 if explicit or not automatic else .72):continue
                    scores[row_id]=scores.get(row_id,0)+1/(60+rank)
            selected=sorted(scores,key=scores.get,reverse=True)[:max(1,min(int(limit),8))]
            if not selected:return []
            placeholders=','.join('?' for _ in selected)
            rows=db.execute(f'SELECT rowid,document_id,title,content FROM knowledge_chunks WHERE rowid IN ({placeholders})',selected).fetchall()
            by_id={row['rowid']:row for row in rows}
            def excerpt(content):
                if not automatic or len(content)<=1000:return content
                # Keep the most relevant window even for matches near the end of a chunk.
                starts=range(0,len(content)-999,250)
                windows=[content[i:i+1000] for i in starts]+[content[-1000:]]
                return max(windows,key=lambda part:len(set(re.findall(r'[\w-]{2,}',part.lower())).intersection(terms)))
            return [{'document_id':int(by_id[row_id]['document_id']),'title':by_id[row_id]['title'],
                     'content':excerpt(by_id[row_id]['content']),'score':round(scores[row_id],6)}
                    for row_id in selected if row_id in by_id]

    def _query_vector(self,query):
        # Cache only local query vectors, never retrieved text or document IDs.
        text='search_query: '+query.strip()[:1500]
        key=hashlib.sha256(text.encode()).digest()
        with self._vector_lock:
            if key in self._vectors:
                self._vectors.move_to_end(key)
                return self._vectors[key]
        result=self._embed([text],prefix='')
        if result:
            with self._vector_lock:
                self._vectors[key]=result
                if len(self._vectors)>32:self._vectors.popitem(last=False)
        return result

    @staticmethod
    def _embed(texts,prefix):
        if not texts:return None
        try:
            import psutil
            if psutil.virtual_memory().available < 1.5*1024**3:return None
            from extensions.engines.model_router import api
            response=api('/api/embed',{'model':EMBEDDING_MODEL,
                'input':[prefix+text for text in texts], 'keep_alive':0,
                'options':{'num_thread':2,'num_gpu':0}},timeout=3 if not prefix else 120)
            result=response.get('embeddings',[])
            if len(result)!=len(texts):return None
            packed=[]
            from array import array
            for vector in result:
                if len(vector)!=EMBEDDING_DIMENSIONS:return None
                norm=math.sqrt(sum(float(value)*float(value) for value in vector)) or 1.0
                packed.append(array('f',(float(value)/norm for value in vector)).tobytes())
            return packed
        except Exception:
            return None

    @staticmethod
    def _semantic_matches(db,query_embedding,limit):
        import numpy as np
        rows=db.execute('SELECT c.rowid,v.embedding FROM knowledge_vectors v '
                        'JOIN knowledge_chunks c ON c.rowid=v.chunk_id '
                        'WHERE v.model=? AND v.dimensions=?',
                        (EMBEDDING_MODEL,EMBEDDING_DIMENSIONS)).fetchall()
        if not rows:return []
        matrix=np.frombuffer(b''.join(row['embedding'] for row in rows),dtype=np.float32)
        matrix=matrix.reshape((len(rows),EMBEDDING_DIMENSIONS))
        vector=np.frombuffer(query_embedding,dtype=np.float32)
        similarities=matrix@vector
        top=np.argpartition(similarities,-min(limit,len(rows)))[-min(limit,len(rows)):]
        order=top[np.argsort(similarities[top])[::-1]]
        return [(rows[int(index)]['rowid'],float(similarities[index])) for index in order]
