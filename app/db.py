import os
import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(os.environ['DATABASE_URL'], row_factory=dict_row,
                           connect_timeout=10, options='-c statement_timeout=15000')
