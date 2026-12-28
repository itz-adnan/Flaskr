import psycopg
from psycopg.rows import dict_row
import click
from flask import current_app, g

def get_db():
    if 'db' not in g:
        database_url = current_app.config['DATABASE_URL']

        if not database_url:
            raise RuntimeError("DATABASE_URL is not configured.")

        g.db = psycopg.connect(database_url, row_factory=dict_row)

    return g.db


def close_db(e=None):
    db = g.pop('db', None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with current_app.open_resource('schema.sql') as f:
        schema = f.read().decode('utf8')

    for statement in schema.split(';'):
        if statement.strip():
            db.execute(statement)

    db.commit()


@click.command('init-db')
def init_db_command():
    """Create database tables if they do not exist."""
    init_db()
    click.echo('Initialized the database.')


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)