import mysql.connector
from mysql.connector import Error
import os

class Database:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Database, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        self.connection = None
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': 'P@ssw0rd',  # Update with your MySQL password
            'database': 'stamina'
        }
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(**self.config)
            print("✅ Database connection established")
            return self.connection
        except Error as e:
            print(f"❌ Error connecting to MySQL: {e}")
            return None
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Database connection closed")
    
    def execute_query(self, query, params=None, fetch=False):
        cursor = None
        try:
            if not self.connection or not self.connection.is_connected():
                self.connect()
            
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch:
                if query.strip().upper().startswith('SELECT'):
                    result = cursor.fetchall()
                else:
                    result = cursor.fetchone()
                return result
            
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"❌ Error executing query: {e}")
            if self.connection:
                self.connection.rollback()
            return None
        finally:
            if cursor:
                cursor.close()
    
    def initialize_database(self):
        """Create database and tables if they don't exist"""
        try:
            print("🔄 Initializing database...")
            
            # First connect without database
            temp_config = self.config.copy()
            temp_config.pop('database')
            conn = mysql.connector.connect(**temp_config)
            cursor = conn.cursor()
            
            # Create database
            cursor.execute("CREATE DATABASE IF NOT EXISTS gym")
            print("✅ Database 'gym' created/verified")
            cursor.close()
            conn.close()
            
            # Now connect to gym database
            self.connect()
            
            # Create tables
            sql_commands = [
                """
                CREATE TABLE IF NOT EXISTS members (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    member_code VARCHAR(20) UNIQUE NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100),
                    phone VARCHAR(20),
                    photo VARCHAR(255),
                    gender ENUM('male','female'),
                    date_of_birth DATE,
                    marital_status ENUM('single','married'),
                    occupation VARCHAR(50),
                    job_title VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS programs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) UNIQUE NOT NULL
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS packages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    program_id INT NOT NULL,
                    name VARCHAR(100) NOT NULL,
                    total_sessions INT NULL,
                    duration_days INT NULL,
                    price DECIMAL(10,2),
                    freeze_days_allowed INT DEFAULT 0,
                    invitations_allowed INT DEFAULT 0,
                    FOREIGN KEY (program_id) REFERENCES programs(id)
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role ENUM('admin','employee','coach') NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS subscriptions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    member_id INT NOT NULL,
                    program_id INT NOT NULL,
                    package_id INT NOT NULL,
                    coach_id INT NULL,
                    created_by INT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    total_sessions INT,
                    remaining_sessions INT,
                    freeze_days_remaining INT DEFAULT 0,
                    invitations_remaining INT DEFAULT 0,
                    status ENUM('active','expired','frozen') DEFAULT 'active',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (member_id) REFERENCES members(id),
                    FOREIGN KEY (program_id) REFERENCES programs(id),
                    FOREIGN KEY (package_id) REFERENCES packages(id),
                    FOREIGN KEY (coach_id) REFERENCES users(id),
                    FOREIGN KEY (created_by) REFERENCES users(id)
                );
                """,
                """
                CREATE TABLE IF NOT EXISTS checkins (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    member_id INT NOT NULL,
                    subscription_id INT NOT NULL,
                    checkin_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    checkin_type ENUM('gym','session','group','pt') NOT NULL,
                    notes VARCHAR(255),
                    created_by INT NOT NULL,
                    FOREIGN KEY (member_id) REFERENCES members(id),
                    FOREIGN KEY (subscription_id) REFERENCES subscriptions(id),
                    FOREIGN KEY (created_by) REFERENCES users(id)
                );
                """
            ]
            
            cursor = self.connection.cursor()
            
            for command in sql_commands:
                cursor.execute(command)
            
            # Insert default data
            self._insert_default_data()
            
            self.connection.commit()
            cursor.close()
            print("✅ Database initialized successfully")
            
        except Error as e:
            print(f"❌ Error initializing database: {e}")
    
    def _insert_default_data(self):
        """Insert default programs, packages, and admin user"""
        cursor = self.connection.cursor()
        
        # Insert programs
        programs = [
            ('Gym Membership',),
            ('Personal Training',),
            ('Group Session',),
            ('Triathlon Training',),
            ('IPC',),
            ('Cycling',),
            ('Hyrox Training',)
        ]
        
        cursor.executemany("""
            INSERT IGNORE INTO programs (name) VALUES (%s)
        """, programs)
        
        # Get program IDs
        cursor.execute("SELECT id, name FROM programs")
        program_dict = {name: id for id, name in cursor.fetchall()}
        
        # Insert packages
        packages = [
            (program_dict['Gym Membership'], 'Annual Membership', None, 365, 5000.00, 30, 10),
            (program_dict['Personal Training'], 'PT 12 Sessions', 12, None, 2400.00, 0, 0),
            (program_dict['Group Session'], 'Group 8 Sessions', 8, None, 800.00, 0, 0)
        ]
        
        cursor.executemany("""
            INSERT IGNORE INTO packages 
            (program_id, name, total_sessions, duration_days, price, freeze_days_allowed, invitations_allowed)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, packages)
        
        # Insert default admin user (password: admin123)
        cursor.execute("""
            INSERT IGNORE INTO users (username, password, role) 
            VALUES ('admin', 'admin123', 'admin')
        """)
        
        self.connection.commit()
        cursor.close()
        print("✅ Default data inserted")

# Singleton instance
db = Database()