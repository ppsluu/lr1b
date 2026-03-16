import csv
import os
import sqlite3


class DB:
    def __init__(self, db):
        self.c = sqlite3.connect(db)

    def close(self):
        self.c.close()


    def col_sort(self, t, k, asc=True):
        o = "ASC" if asc else "DESC"
        cur = self.c.cursor()
        cur.execute(f"SELECT {k} FROM {t} ORDER BY {k} {o}")
        a = cur.fetchall()
        for r in a:
            print(r[0])
        return a


    def id_rng(self, t, a, b, idc="id"):
        cur = self.c.cursor()
        cur.execute(
            f"SELECT * FROM {t} WHERE {idc} BETWEEN ? AND ? ORDER BY {idc}",
            (a, b),
        )
        x = cur.fetchall()
        for r in x:
            print(r)
        return x


    def id_del(self, t, a, b, idc="id"):
        cur = self.c.cursor()
        cur.execute(
            f"DELETE FROM {t} WHERE {idc} BETWEEN ? AND ?",
            (a, b),
        )
        self.c.commit()
        return cur.rowcount


    def info(self, t):
        cur = self.c.cursor()
        cur.execute(f"PRAGMA table_info({t})")
        a = cur.fetchall()
        for r in a:
            print(r)
        return a


    def find(self, t, k, v):
        cur = self.c.cursor()
        cur.execute(f"SELECT * FROM {t} WHERE {k} = ?", (v,))
        a = cur.fetchall()
        for r in a:
            print(r)
        return a


    def drop(self, t):
        cur = self.c.cursor()
        cur.execute(f"DROP TABLE IF EXISTS {t}")
        self.c.commit()


    def col_add(self, t, k, tp="TEXT"):
        cur = self.c.cursor()
        cur.execute(f"ALTER TABLE {t} ADD COLUMN {k} {tp}")
        self.c.commit()

    def col_del(self, t, k):
        cur = self.c.cursor()
        cur.execute(f"ALTER TABLE {t} DROP COLUMN {k}")
        self.c.commit()


    def csv_exp(self, t, pth):
        cur = self.c.cursor()
        cur.execute(f"SELECT * FROM {t}")
        a = cur.fetchall()
        ns = [d[0] for d in cur.description] if cur.description else []

        os.makedirs(os.path.dirname(pth) or ".", exist_ok=True)
        with open(pth, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(ns)
            for r in a:
                w.writerow([r[n] for n in ns])

    def csv_imp(self, t, pth, mk=True):
        with open(pth, "r", newline="", encoding="utf-8-sig") as f:
            rd = csv.reader(f, delimiter=";")
            h = next(rd, None)
            if not h:
                return 0

            cur = self.c.cursor()
            cur.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (t,),
            )
            ex = cur.fetchone() is not None

            if (not ex) and mk:
                d = ", ".join([f"{k} TEXT" for k in h])
                cur.execute(f"CREATE TABLE {t} ({d})")

            qs = ",".join(["?"] * len(h))
            ks = ",".join(h)
            n = 0
            for r in rd:
                if len(r) != len(h):
                    continue
                cur.execute(f"INSERT INTO {t} ({ks}) VALUES ({qs})", r)
                n += 1
            self.c.commit()
            return n

