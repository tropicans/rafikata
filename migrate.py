import sqlite3
from app import app, db

source = sqlite3.connect('file:/legacy/app.db?mode=ro&immutable=1', uri=True)
with app.app_context(), db().transaction():
    pg = db()
    pg.execute('lock table users, docs in access exclusive mode')
    if pg.execute('select 1 from users union all select 1 from docs').fetchone():
        raise RuntimeError('Target database must be empty')
    for table, fields in [('users','id,name,pwd'), ('docs','id,owner,name,raw,changes,mode')]:
        count = 0
        for row in source.execute(f'select {fields} from {table} order by rowid'):
            params = ','.join(['%s']*len(row))
            saved = pg.execute(f'insert into {table}({fields}) values({params}) returning {fields}',row).fetchone()
            if tuple(saved.values()) != row:
                raise RuntimeError('Data mismatch')
            count += 1
        print(table, count, 'verified')
    pg.execute("select setval('users_id_seq', greatest(2,coalesce(max(id),0)+1),false) from users")
