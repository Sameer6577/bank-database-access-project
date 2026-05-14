#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Feb 28 10:59:50 2026

@author: sameerkhalifa
"""

#Test User: Pat
#Test User Password: Hello


"""
Bank_connector.py

Provides utilities to connect to the 'bank' PostgreSQL database and query
transaction data securely using a vault file. 
"""

from typing import Optional
import os
import psycopg2
from psycopg2.extensions import connection
import pandas as pd


def connect_to_bank(vault_file: str,
                    host: str = "localhost",
                    port: int = 5432,
                    dbname: str = "bank") -> Optional[connection]:
    """
    Connect to the 'bank' database using credentials from a vault file.
    """

    # The try block attempts to run the code that could cause errors
    # (like the vault file not existing or the database failing to connect).
    # If an error happens, the except blocks "catch" the error so the program
    # does not crash, and instead prints a helpful message and returns None.
    try:
        vault_file = os.path.expanduser(vault_file)
        with open(vault_file, "r", encoding="utf-8") as file:
            lines = file.read().splitlines()
            if len(lines) < 2:
                raise ValueError("Vault file must have username on line 1 and password on line 2.")
            username = lines[0].strip()
            password = lines[1].strip()

        conn = psycopg2.connect(
            dbname=dbname,
            user=username,
            password=password,
            host=host,
            port=port
        )
        print(f"Successfully connected to database '{dbname}' as user '{username}'.")
        return conn

    except FileNotFoundError:
        print(f"Error: Vault file '{vault_file}' not found.")
        return None
    except (psycopg2.OperationalError, ValueError) as error:
        print(f"Error: Failed to connect to database: {error}")
        return None


def transactions_by_month(conn: connection, year: int, month: int) -> pd.DataFrame:
    """
    Fetches transactions for a specific month and year from the 'transaction' table.

    Args:
        conn (connection): PostgreSQL connection object
        year (int): Desired year (e.g., 2025)
        month (int): Desired month (1-12)

    Returns:
        pd.DataFrame: Transactions DataFrame excluding 'account_id'.
                      If invalid month/year, returns one-row DataFrame with -1 values.
    """
    # Define the columns we want (excluding account_id)
    columns = ['txn_id', 'txn_date', 'txn_type_cd', 'amount', 'teller_emp_id',
               'execution_branch_id', 'funds_avail_date', 'trial104']
    
    # Default error DataFrame with -1 values
    error_df = pd.DataFrame([[-1] * len(columns)], columns=columns)

    # Validate month/year
    if not (1 <= month <= 12) or year < 1900:
        print("Warning: Invalid month or year provided.")
        return error_df

    try:
        # Query transactions for the month/year
        query = f"""
            SELECT txn_id, txn_date, txn_type_cd, amount, teller_emp_id,
                   execution_branch_id, funds_avail_date, trial104
            FROM transaction
            WHERE EXTRACT(YEAR FROM txn_date) = {year}
              AND EXTRACT(MONTH FROM txn_date) = {month};
        """
        df = pd.read_sql_query(query, conn)

        if df.empty:
            print("Warning: No transactions found for this month/year.")
            return error_df

        return df

    except Exception as e:
        print(f"Error querying transactions: {e}")
        return error_df
    

    