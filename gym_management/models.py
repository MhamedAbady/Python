from datetime import datetime
from database import db

class Member:
    def __init__(self, **kwargs):
        self.id = kwargs.get('id')
        self.member_code = kwargs.get('member_code')
        self.name = kwargs.get('name')
        self.email = kwargs.get('email')
        self.phone = kwargs.get('phone')
        self.photo = kwargs.get('photo')
        self.gender = kwargs.get('gender')
        self.date_of_birth = kwargs.get('date_of_birth')
        self.marital_status = kwargs.get('marital_status')
        self.occupation = kwargs.get('occupation')
        self.job_title = kwargs.get('job_title')
        self.created_at = kwargs.get('created_at')
    
    def save(self):
        if self.id:
            # Update existing member
            query = """
                UPDATE members SET 
                member_code = %s, name = %s, email = %s, phone = %s,
                photo = %s, gender = %s, date_of_birth = %s, 
                marital_status = %s, occupation = %s, job_title = %s
                WHERE id = %s
            """
            params = (
                self.member_code, self.name, self.email, self.phone,
                self.photo, self.gender, self.date_of_birth,
                self.marital_status, self.occupation, self.job_title, self.id
            )
        else:
            # Insert new member
            query = """
                INSERT INTO members 
                (member_code, name, email, phone, photo, gender, date_of_birth, 
                 marital_status, occupation, job_title)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            params = (
                self.member_code, self.name, self.email, self.phone,
                self.photo, self.gender, self.date_of_birth,
                self.marital_status, self.occupation, self.job_title
            )
        
        try:
            result = db.execute_query(query, params)
            if not self.id:
                self.id = result
            return self.id
        except Exception as e:
            print(f"❌ Error saving member: {e}")
            return None
    
    @staticmethod
    def get_all():
        query = "SELECT * FROM members ORDER BY name"
        return db.execute_query(query, fetch=True)
    
    @staticmethod
    def get_by_id(member_id):
        query = "SELECT * FROM members WHERE id = %s"
        result = db.execute_query(query, (member_id,), fetch=True)
        if result:
            return Member(**result[0])
        return None
    
    @staticmethod
    def get_by_code(member_code):
        query = "SELECT * FROM members WHERE member_code = %s"
        result = db.execute_query(query, (member_code,), fetch=True)
        if result:
            return Member(**result[0])
        return None
    
    @staticmethod
    def search(search_term):
        query = """
            SELECT * FROM members 
            WHERE name LIKE %s OR member_code LIKE %s OR phone LIKE %s OR email LIKE %s
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        return db.execute_query(query, (search_pattern, search_pattern, search_pattern, search_pattern), fetch=True)

class Subscription:
    @staticmethod
    def get_active_subscriptions():
        query = """
            SELECT s.*, m.name as member_name, p.name as program_name,
                   pk.name as package_name
            FROM subscriptions s
            JOIN members m ON s.member_id = m.id
            JOIN programs p ON s.program_id = p.id
            JOIN packages pk ON s.package_id = pk.id
            WHERE s.status = 'active'
            ORDER BY s.end_date
        """
        return db.execute_query(query, fetch=True)

class CheckIn:
    @staticmethod
    def get_today_checkins():
        query = """
            SELECT c.*, m.name as member_name, m.member_code,
                   s.total_sessions, s.remaining_sessions
            FROM checkins c
            JOIN members m ON c.member_id = m.id
            JOIN subscriptions s ON c.subscription_id = s.id
            WHERE DATE(c.checkin_time) = CURDATE()
            ORDER BY c.checkin_time DESC
        """
        return db.execute_query(query, fetch=True)

class Report:
    @staticmethod
    def get_member_count():
        query = "SELECT COUNT(*) as count FROM members"
        result = db.execute_query(query, fetch=True)
        return result[0]['count'] if result else 0
    
    @staticmethod
    def get_active_subscriptions_count():
        query = "SELECT COUNT(*) as count FROM subscriptions WHERE status = 'active'"
        result = db.execute_query(query, fetch=True)
        return result[0]['count'] if result else 0
    
    @staticmethod
    def get_today_checkins_count():
        query = "SELECT COUNT(*) as count FROM checkins WHERE DATE(checkin_time) = CURDATE()"
        result = db.execute_query(query, fetch=True)
        return result[0]['count'] if result else 0