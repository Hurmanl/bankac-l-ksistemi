"""Analiz geçmişi (SQLite). Kişisel kimlik bilgisi saklanmaz; yalnızca başvuru etiketi ve sayısal alanlar."""
import json, sqlite3
from datetime import datetime
import pandas as pd
from . import config as C


def _connect(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS analyses(id INTEGER PRIMARY KEY, created TEXT, kind TEXT, "
                "label TEXT, loan_amnt REAL, term INTEGER, annual_inc REAL, pd REAL, threshold REAL, payload TEXT)")
    return con


def save(label, app, pd_, threshold, kind="analiz", path=None):
    con = _connect(path or C.DB_FILE)
    with con:
        con.execute("INSERT INTO analyses(created,kind,label,loan_amnt,term,annual_inc,pd,threshold,payload) VALUES(?,?,?,?,?,?,?,?,?)",
                    (datetime.now().isoformat(timespec="seconds"), kind, label, app["loan_amnt"], app["term"],
                     app["annual_inc"], pd_, threshold, json.dumps(app, default=float)))
    con.close()


def load(kind=None, path=None):
    con = _connect(path or C.DB_FILE)
    df = pd.read_sql("SELECT * FROM analyses" + (" WHERE kind=?" if kind else "") + " ORDER BY id DESC",
                     con, params=(kind,) if kind else None)
    con.close()
    return df


def clear(kind, path=None):
    con = _connect(path or C.DB_FILE)
    with con:
        con.execute("DELETE FROM analyses WHERE kind=?", (kind,))
    con.close()
