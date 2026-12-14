import sqlite3

from pathlib import Path

DATABASE = Path(__file__).with_name("portfolio.db")


def initialize_database():
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id TEXT NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                category TEXT,
                language TEXT,
                status TEXT,
                github_url TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()

def add_project(owner_id, name, description, category, language, status, github_url):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO projects (
                owner_id, name, description, category,
                language, status, github_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            owner_id, name, description, category,
            language, status, github_url
        ))

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()



def get_projects(owner_id):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM projects
            WHERE owner_id = ?
            ORDER BY created_at DESC, id DESC
        """, (owner_id,))

        return cursor.fetchall()

    finally:
        connection.close()


def get_project(owner_id, project_id):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM projects
            WHERE id = ? AND owner_id = ?
        """, (project_id, owner_id))

        return cursor.fetchone()

    finally:
        connection.close()




def delete_project(owner_id, project_id):
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM projects
            WHERE id = ? AND owner_id = ?
        """, (project_id, owner_id))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()



def update_project(owner_id, project_id, name, description,
                   category, language, status, github_url):

    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE projects
            SET name = ?,
                description = ?,
                category = ?,
                language = ?,
                status = ?,
                github_url = ?
            WHERE id = ? AND owner_id = ?
        """, (
            name, description, category,
            language, status, github_url,
            project_id, owner_id
        ))

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()