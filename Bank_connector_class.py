#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Feb 28 13:04:07 2026

@author: sameerkhalifa
"""

"""
Bank_connector_class.py

This module defines the `BankDataHandler` class, which manages:
- Vault file credentials
- Connection to the 'bank' PostgreSQL database
- Retrieving transaction data by month/year
- Visualizing transactions per day as a barplot

"""

import Bank_connector  # Import the previous connection module
import pandas as pd
import matplotlib.pyplot as plt


class BankDataHandler:
    """
    A class to manage bank data access and visualization.

    Attributes:
        vault_file (str): Path to vault file containing username/password
        conn (psycopg2.connection): Active database connection object
        data_table (pd.DataFrame): Last retrieved transactions
    """

    def __init__(self, vault_file: str):
        """
        Initializes the BankDataHandler with a vault file.

        Args:
            vault_file (str): Path to vault file
        """
        self.vault_file = vault_file  # Store vault file path
        # Connect to the bank database using the function from Bank_connector.py
        self.conn = Bank_connector.connect_to_bank(vault_file)
        if self.conn is None:
            print("Warning: Database connection could not be established.")
        self.data_table = pd.DataFrame()  # Placeholder for last retrieved data

    def get_transactions(self, year: int, month: int) -> pd.DataFrame:
        """
        Retrieve transactions for a specific month/year from the 'transaction' table.

        Args:
            year (int): Year of transactions
            month (int): Month of transactions (1-12)

        Returns:
            pd.DataFrame: DataFrame of transactions (excluding account_id)
        """
        if self.conn is None:
            print("Error: No active database connection.")
            return pd.DataFrame()
        
        # Use the transactions_by_month function from Bank_connector.py
        self.data_table = Bank_connector.transactions_by_month(self.conn, year, month)
        return self.data_table

    def plot_transactions_by_day(self, year: int, month: int):
        """
        Generate a barplot of the number of transactions per day for a given month/year.
    
        Args:
            year (int): Year of transactions
            month (int): Month of transactions (1-12)
        """
        # Retrieve the data
        df = self.get_transactions(year, month)
        
        # Checks if DataFrame is valid
        if df.empty or df.iloc[0].txn_id == -1:
            print("No valid transaction data to plot.")
            return
        
        #Ensures txn_date is datetime
        df['txn_date'] = pd.to_datetime(df['txn_date'])
        
        # Counts transactions per day
        daily_counts = df.groupby(df['txn_date'].dt.day).size()
        
        # Fills missing days with 0
        import calendar
        num_days = calendar.monthrange(year, month)[1]  # get number of days in month
        all_days = pd.Series(0, index=range(1, num_days + 1))
        daily_counts = all_days.add(daily_counts, fill_value=0)
        
        # Create the bar plot
        plt.figure(figsize=(10, 4))
        daily_counts.plot(kind='bar', color='skyblue')
        plt.title(f'Transactions per day for {month}/{year}')
        plt.xlabel('Day of Month')
        plt.ylabel('Number of Transactions')
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.show()