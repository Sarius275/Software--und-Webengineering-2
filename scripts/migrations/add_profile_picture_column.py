#!/usr/bin/env python
"""
Migration script to add the profile_picture column to the users table.
This standalone script connects to the database and adds the column if it doesn't exist.

Please run from root directory of the project, so it can find the .env file.
"""

import os
import sys


import mariadb
from loguru import logger
from dotenv import load_dotenv


load_dotenv()


def get_db_connection():
    """Create a connection to the MariaDB database using environment variables."""
    try:
        host = "localhost"  # localhost works when running outside Docker
        port = 3306

        logger.info(f"Connecting to database at {host}:{port}")

        conn = mariadb.connect(
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            host=host,
            port=port,
            database=os.getenv("DB_DATABASE"),
        )
        return conn
    except mariadb.Error as exception:
        logger.error(f"Error connecting to MariaDB: {exception}")
        sys.exit(1)


def add_profile_picture_column():
    """Add profile_picture column to the users table if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check if the column already exists
        cursor.execute("""
            SELECT COUNT(*) 
            FROM information_schema.columns 
            WHERE table_name='users' 
            AND column_name='profile_picture'
            AND table_schema=DATABASE()
        """)
        column_exists = cursor.fetchone()[0] > 0

        if column_exists:
            logger.info(
                "Column 'profile_picture' already exists in users table. Migration skipped."
            )
            return

        logger.info("Adding 'profile_picture' column to users table...")
        cursor.execute("""
            ALTER TABLE users 
            ADD COLUMN profile_picture VARCHAR(20) NOT NULL DEFAULT '1.webp'
        """)
        conn.commit()
        logger.success("Successfully added 'profile_picture' column to users table!")

    except mariadb.Error as exception:
        logger.error(f"Migration failed: {exception}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    logger.info("Starting migration: add profile_picture column to users table")
    add_profile_picture_column()
