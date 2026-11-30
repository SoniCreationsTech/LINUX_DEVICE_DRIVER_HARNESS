"""Operator-owned one-use approval ledger; keys/database MUST be outside agent access.

This API authenticates intent, not OS isolation. No privileged action executor exists.
"""
import hmac
import secrets
import sqlite3
import time
from pathlib import Path
from harness.policy import canonical


class Approvals:
    def __init__(self, db: Path, key: bytes):
        if len(key) < 32:
            raise ValueError('approval key must contain at least 32 bytes')
        self.key = key
        self.db = db
        with sqlite3.connect(db) as conn:
            conn.execute('CREATE TABLE IF NOT EXISTS consumed (nonce TEXT PRIMARY KEY)')

    def issue(self, action: str, args: dict, revision: str, ttl: int = 120):
        if action not in {'review', 'publish_intent'} or not 1 <= ttl <= 300:
            raise PermissionError('action or TTL denied')
        payload = dict(action=action, args=args, revision=revision,
                       expires=int(time.time()) + ttl, nonce=secrets.token_hex(16))
        return dict(payload=payload, mac=hmac.digest(self.key, canonical(payload), 'sha256').hex())

    def consume(self, token, action, args, revision):
        try:
            p = token['payload']
            valid = hmac.compare_digest(token['mac'], hmac.digest(self.key, canonical(p), 'sha256').hex())
            if not valid or p['expires'] <= time.time() or (p['action'], p['args'], p['revision']) != (action, args, revision):
                raise PermissionError('approval invalid or expired')
            with sqlite3.connect(self.db) as conn:
                conn.execute('INSERT INTO consumed VALUES (?)', (p['nonce'],))
        except (KeyError, TypeError, ValueError, sqlite3.IntegrityError) as exc:
            raise PermissionError('invalid or replayed approval') from exc
