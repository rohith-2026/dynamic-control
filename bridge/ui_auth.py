"""Short-lived, one-use local launch tickets; browser sessions never see API keys."""
import secrets
import threading
import time


class UISessions:
    def __init__(self):
        self.tickets = {}
        self.sessions = {}
        self.lock = threading.Lock()

    def issue(self):
        with self.lock:
            now = time.monotonic()
            self.tickets = {k:v for k,v in self.tickets.items() if v>now}
            if len(self.tickets)>=16: raise ValueError('Too many pending launches')
            ticket = secrets.token_urlsafe(32)
            self.tickets[ticket] = now+60
            return ticket

    def redeem(self, ticket):
        with self.lock:
            if self.tickets.pop(ticket,0)<=time.monotonic(): return None
            now = time.monotonic()
            self.sessions = {k:v for k,v in self.sessions.items() if v>now}
            if len(self.sessions)>=8: return None
            session = secrets.token_urlsafe(32)
            self.sessions[session] = now+12*3600
            return session

    def valid(self, session):
        with self.lock: return self.sessions.get(session,0)>time.monotonic()

    def revoke(self, session):
        with self.lock: self.sessions.pop(session,None)
