"""Read-only local review window for synthetic continuity data.

Run: PYTHONPATH=python python3 -m axiform_continuity_store.gui PATH
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sqlite3
import stat
import sys
from urllib.parse import quote

from .review import render
from .store import MIGRATIONS, Store, _checksum


def load_review(path):
    """Read a known, unmodified schema without creating or migrating a database."""
    path = Path(path).absolute()
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError('Select a private, owner-only regular database file')
    uri = 'file:' + quote(str(path), safe='/') + '?mode=ro'
    db = sqlite3.connect(uri, uri=True, isolation_level=None)
    db.row_factory = sqlite3.Row
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        versions = {r['version']: r['checksum'] for r in db.execute('SELECT version,checksum FROM schema_migrations')}
        if versions != {version: _checksum(statements) for version, statements in MIGRATIONS}:
            raise ValueError('Unsupported or modified database schema; review unavailable')
        reader = object.__new__(Store)
        reader.db = db
        return render(reader._snapshot())
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(description='Read-only synthetic continuity review')
    parser.add_argument('database', help='Existing local SQLite database')
    args = parser.parse_args()
    try:
        import tkinter as tk
        from tkinter import ttk
        root = tk.Tk()
    except Exception as exc:
        print(f'Cannot open graphical review: {exc}', file=sys.stderr)
        return 1
    root.title('Axiform | Continuity review')
    root.geometry('900x650')
    root.minsize(500, 350)
    frame = ttk.Frame(root, padding=16)
    frame.pack(fill='both', expand=True)
    ttk.Label(frame, text='Continuity review', font=('Helvetica', 20, 'bold')).pack(anchor='w')
    ttk.Label(frame, text='SYNTHETIC DATA ONLY · READ ONLY · NO APPROVALS').pack(anchor='w', pady=(2, 12))
    area = ttk.Frame(frame)
    area.pack(fill='both', expand=True)
    content = tk.Text(area, wrap='word', padx=12, pady=12, state='disabled')
    scroll = ttk.Scrollbar(area, orient='vertical', command=content.yview)
    content.configure(yscrollcommand=scroll.set)
    scroll.pack(side='right', fill='y')
    content.pack(side='left', fill='both', expand=True)

    def refresh():
        try:
            message = load_review(args.database)
        except (OSError, ValueError, sqlite3.Error) as exc:
            message = 'Unable to load review. Check the database and permissions.\n' + str(exc)
        content.configure(state='normal')
        content.delete('1.0', 'end')
        content.insert('1.0', message)
        content.configure(state='disabled')

    ttk.Button(frame, text='Refresh', command=refresh).pack(anchor='e', pady=(10, 0))
    refresh()
    root.mainloop()
    return 0


if __name__ == '__main__':
    sys.exit(main())
