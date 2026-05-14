#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Feb 28 10:59:50 2026

@author: sameerkhalifa
"""

#Test User: Pat
#Test User Password: Hello


"""
db_connector.py

This module provides a secure way to connect to the 'bank' PostgreSQL database
using credentials stored in a vault file. The vault file contains:
- Line 1: Username
- Line 2: Password

It avoids putting passwords directly in your code.
"""

# Import necessary libraries
from typing import Optional  # For type hinting
import psycopg2  # PostgreSQL adapter for Python
from psycopg2.extensions import connection  # Type for database connection objects


def connect_to_bank(vault_file: str,
                    host: str = "localhost",
                    port: int = 5432,
                    dbname: str = "bank") -> Optional[connection]:
    """
    Connects to the 'bank' database using a vault file for credentials.

    Args:
        vault_file (str): Path to the vault file with username and password.
        host (str): Database server hostname. Default is 'localhost'.
        port (int): Database server port. Default is 5432.
        dbname (str): Database name. Default is 'bank'.

    Returns:
        psycopg2.extensions.connection | None: Returns the connection object if successful,
        otherwise returns None.
    """

    try:
        # Open the vault file in read mode
        with open(vault_file, "r", encoding="utf-8") as file:
            # Read all lines and remove newline characters
            lines = file.read().splitlines()

            # Check if file has at least two lines
            if len(lines) < 2:
                raise ValueError("Vault file must have username on line 1 and password on line 2.")

            # First line is the username
            username = lines[0].strip()
            # Second line is the password
            password = lines[1].strip()

        # Attempt to connect to PostgreSQL using psycopg2
        conn = psycopg2.connect(
            dbname=dbname,   # Database name
            user=username,   # Username from vault
            password=password,  # Password from vault
            host=host,       # Hostname
            port=port        # Port
        )

        # Print success message
        print(f"Successfully connected to database '{dbname}' as user '{username}'.")

        # Return the connection object for use in queries
        return conn

    except FileNotFoundError:
        # Vault file does not exist
        print(f"Error: Vault file '{vault_file}' not found.")
        return None
    except (psycopg2.OperationalError, ValueError) as error:
        # Connection failed or vault file format is wrong
        print(f"Error: Failed to connect to database: {error}")
        return None


# Optional test if running this script directly
if __name__ == "__main__":
    # Replace the path with your actual vault file location
    vault_path = "~/Desktop/Data Science Class 2(Python and SQL)/Project 2/vault.txt"
    
    # Connect to the database
    conn = connect_to_bank(vault_path)
    
    # Close connection if it was successful
    if conn:
        conn.close()
    
    