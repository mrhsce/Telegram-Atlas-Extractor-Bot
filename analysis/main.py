#!/usr/bin/python

import sqlite3
from sqlite3 import Error
import csv
import argparse
import os


def create_connection(db_file):
    """ create a database connection to the SQLite database
        specified by the db_file
    :param db_file: database file
    :return: Connection object or None
    """
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except Error as e:
        print(e)

    return None


def select_message_count_and_length(conn, self):
    cur = conn.cursor()
    cur.execute("""
    SELECT t1.name as name, t1.id as id, t1.message_count_from_me, t1.text_length_from_me, t1.avg_text_length_from_me,
     t2.message_count_to_me, t2.text_length_to_me, t2.avg_text_length_to_me
FROM 
    (select persons.id as id ,persons.name as name, count(*) as message_count_from_me, sum(length(text)) as text_length_from_me,
     round(avg(length(text))) as avg_text_length_from_me
                    from messages join persons on messages.chatId = persons.id
                    where sender_id = ?
                    group by persons.id ,persons.name) t1
        JOIN
    (select persons.id as id ,persons.name as name, count(*) as message_count_to_me, sum(length(text)) as text_length_to_me,
     round(avg(length(text))) as avg_text_length_to_me
                    from messages join persons on messages.chatId = persons.id
                    where sender_id != ?
                    group by persons.id ,persons.name) t2
        ON (t1.id = t2.id)
                    """, (self, self))

    rows = cur.fetchall()

    with open('message_count.csv', mode='w') as employee_file:
        employee_writer = csv.writer(employee_file, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)

        employee_writer.writerow(['نام', 'شناسه', 'تعداد پیام از من', 'طول پیام از من', 'متوسط طول پیام از من',
                                  'تعداد پیام به من', 'طول پیام به من', 'متوسط طول پیام به من'])
        for row in rows:
            employee_writer.writerow([row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]])


def main():
    parser = argparse.ArgumentParser(description='Analyze Telegram messages stored in a SQLite DB')
    parser.add_argument('--db', dest='database', default=os.path.join('..', 'telegram.db'),
                        help='Path to the SQLite database file containing messages (default: ../telegram.db)')
    parser.add_argument('--self-id', dest='self_id', type=int, required=True,
                        help='Your Telegram user id (integer) used to determine messages from/to you')

    args = parser.parse_args()

    database = args.database
    self = args.self_id

    # create a database connection
    conn = create_connection(database)
    with conn:
        print("1. Message count and length:")
        select_message_count_and_length(conn, self)


if __name__ == '__main__':
    main()
