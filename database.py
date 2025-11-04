# database.py
# Database Connection and CRUD Operations for Multiple Tables

import mysql.connector
from mysql.connector import Error

class DatabaseManager:
    """Handles all database operations for multiple tables"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.db_name = None  # <-- ADDED
    
    def connect(self, db_config):  # <-- MODIFIED
        """Establish database connection"""
        try:
            # db_config is a dictionary: {'host': ..., 'user': ..., 'password': ..., 'database': ...}
            self.connection = mysql.connector.connect(**db_config)
            if self.connection.is_connected():
                self.cursor = self.connection.cursor(dictionary=True)
                db_info = self.connection.get_server_info()
                self.db_name = db_config.get('database')  # <-- ADDED
                return True, f"Connected to MySQL Server version {db_info}"
        except Error as e:
            return False, f"Error connecting to MySQL: {e}"

    def get_db_name(self):  # <-- ADDED
        """Get the name of the connected database"""
        return self.db_name
    
    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()
    
    def test_connection(self):
        """Test if connection is still active"""
        try:
            if self.connection and self.connection.is_connected():
                return True
            return False
        except:
            return False
    
    def get_all_tables(self):
        """Get list of all tables in the database"""
        try:
            self.cursor.execute("SHOW TABLES")
            tables = [table[list(table.keys())[0]] for table in self.cursor.fetchall()]
            return True, tables
        except Error as e:
            return False, f"Error getting tables: {e}"
    
    def fetch_all_records(self, table_name):
        """Fetch all records from a specific table"""
        try:
            query = f"SELECT * FROM {table_name}"
            self.cursor.execute(query)
            records = self.cursor.fetchall()
            return True, records
        except Error as e:
            return False, f"Error fetching records: {e}"
    
    def add_record(self, table_name, data):
        """Add a new record to a specific table"""
        try:
            columns = ', '.join(data.keys())
            placeholders = ', '.join(['%s'] * len(data))
            query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
            
            self.cursor.execute(query, list(data.values()))
            self.connection.commit()
            return True, "Record added successfully!"
        except Error as e:
            self.connection.rollback()
            return False, f"Error adding record: {e}"
    
    def update_record(self, table_name, record_id_col, record_id, data):
        """Update an existing record in a specific table"""
        try:
            set_clause = ', '.join([f"{col} = %s" for col in data.keys()])
            query = f"UPDATE {table_name} SET {set_clause} WHERE {record_id_col} = %s"
            
            values = list(data.values()) + [record_id]
            self.cursor.execute(query, values)
            self.connection.commit()
            return True, "Record updated successfully!"
        except Error as e:
            self.connection.rollback()
            return False, f"Error updating record: {e}"
    
    def delete_record(self, table_name, record_id_col, record_id):
        """Delete a record from a specific table"""
        try:
            query = f"DELETE FROM {table_name} WHERE {record_id_col} = %s"
            self.cursor.execute(query, (record_id,))
            self.connection.commit()
            
            if self.cursor.rowcount > 0:
                return True, "Record deleted successfully!"
            else:
                return False, "No record found with the given ID"
        except Error as e:
            self.connection.rollback()
            return False, f"Error deleting record: {e}"
    
    def search_records(self, table_name, search_term, search_column):
        """Search records in a specific table by a specific column"""
        try:
            query = f"SELECT * FROM {table_name} WHERE {search_column} LIKE %s"
            self.cursor.execute(query, (f"%{search_term}%",))
            records = self.cursor.fetchall()
            return True, records
        except Error as e:
            return False, f"Error searching records: {e}"
    
    def get_table_structure(self, table_name):
        """Get the structure/schema of a specific table"""
        try:
            query = f"DESCRIBE {table_name}"
            self.cursor.execute(query)
            structure = self.cursor.fetchall()
            return True, structure
        except Error as e:
            return False, f"Error fetching table structure: {e}"
    
    def get_record_count(self, table_name):
        """Get the total number of records in a table"""
        try:
            query = f"SELECT COUNT(*) as count FROM {table_name}"
            self.cursor.execute(query)
            result = self.cursor.fetchone()
            return True, result['count']
        except Error as e:
            return False, f"Error counting records: {e}"