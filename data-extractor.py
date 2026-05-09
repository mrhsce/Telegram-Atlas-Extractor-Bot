import os
import sqlite3

from telethon.sync import TelegramClient
from telethon.tl import types



def create_connection(db_file):
    """ create a database connection to the SQLite database
        specified by db_file
    :param db_file: database file
    :return: Connection object or None
    """
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except Error as e:
        print(e)

    return None


def insert_post(conn, post):
    """
    Create a new project into the projects table
    :param conn:
    :param project:
    :return: project id
    """
    sql = ''' INSERT INTO posts(id, text, date, photo_id, photo_access_hash, photo_file_reference, photo_size)
              VALUES(?,?, ?, ?, ?, ?, ?) '''
    cur = conn.cursor()
    output = cur.execute(sql, post)


def create_table(conn, create_table_sql):
    """ create a table from the create_table_sql statement
    :param conn: Connection object
    :param create_table_sql: a CREATE TABLE statement
    :return:
    """
    c = conn.cursor()
    c.execute(create_table_sql)


def get_posts(conn):
    cur = conn.cursor()
    cur.execute("""
    SELECT * FROM posts""", ())

    row = cur.fetchone()

    return row



def prepareDatabase():
    database = 'telegram.db'
    sql_create_posts_table = """ CREATE TABLE IF NOT EXISTS posts (
                                        id integer PRIMARY KEY,
                                        text text,
                                        date text,
                                        photo_id integer,
                                        photo_access_hash integer,
                                        photo_file_reference BLOB,
                                        photo_size integer,
                                        photo_text text
                                    ); """

    # create a database connection
    conn = create_connection(database)
    if conn is not None:
        # create projects table
        create_table(conn, sql_create_posts_table)
    else:
        print("Error! cannot create the database connection.")
    return conn

def callback(current, total):
    print('Downloaded', current, 'out of', total,
          'bytes: {:.2%}'.format(current / total))

def select_all_tasks(conn):
    """
    Query all rows in the tasks table
    :param conn: the Connection object
    :return:
    """
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks")

    rows = cur.fetchall()

    for row in rows:
        print(row)

# Use environment variables or replace the placeholders below with your
# Telegram API credentials. It's recommended to set these as environment
# variables instead of hardcoding them in the source.
api_id = int(os.environ.get('TELEGRAM_API_ID', '0'))
api_hash = os.environ.get('TELEGRAM_API_HASH', 'YOUR_API_HASH')

# Session name (file) - can be overridden with TELEGRAM_SESSION env var
session_name = os.environ.get('TELEGRAM_SESSION', 'dataExtractor')

# The first parameter is the .session file name (absolute paths allowed)
with TelegramClient(session_name, api_id, api_hash) as client:
    conn = prepareDatabase()
    # row = get_posts(conn)
    # client.download_file(
    #     types.InputPhotoFileLocation(
    #         id=row[3],
    #         access_hash=row[4],
    #         file_reference=row[5],
    #         thumb_size='y'
    #     ),
    #     str(row[0]) + '.jpg',
    #     file_size=row[6],
    #     progress_callback=callback
    # )
    with conn:
        for dialog in client.iter_dialogs():
            if dialog.is_channel:
                print(dialog.name)
                # create_person(conn, (dialog.id, dialog.name))
                for message in client.iter_messages(dialog.id):
                    # message.media.photo.
                    if message.text and message.media and hasattr(message.media, 'photo'):
                        print(message.id)
                        # path = client.download_file(message.media., progress_callback=callback)
                        # path = message.download_media()
                        # print(message.date)
                        # print(message.text)
                        post = (message.id, message.text, message.date, message.media.photo.id, message.media.photo.access_hash, message.media.photo.file_reference, message.media.photo.sizes[3].size if len(message.media.photo.sizes) == 4 else 100000)
                        insert_post(conn, post)