import os
import subprocess
import getpass
import mysql.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_database():
    """Set up the MySQL database for Medicare Hospital Management System"""
    print("Setting up Medicare Hospital Management System Database")
    print("======================================================")
    
    # Get MySQL credentials
    mysql_user = input("Enter MySQL username (default: root): ") or "root"
    mysql_password = getpass.getpass("Enter MySQL password (leave blank if none): ")
    
    try:
        # Test connection
        conn = mysql.connector.connect(
            host="localhost",
            user=mysql_user,
            password=mysql_password
        )
        conn.close()
        
        # Update .env file
        with open('.env', 'r') as file:
            env_content = file.read()
        
        env_content = env_content.replace('MYSQL_USER=root', f'MYSQL_USER={mysql_user}')
        env_content = env_content.replace('MYSQL_PASSWORD=', f'MYSQL_PASSWORD={mysql_password}')
        
        with open('.env', 'w') as file:
            file.write(env_content)
        
        # Execute SQL script
        if os.name == 'nt':  # Windows
            command = f'mysql -u {mysql_user} -p{mysql_password} < database/setup.sql'
        else:  # Unix/Linux/Mac
            command = f'mysql -u {mysql_user} -p"{mysql_password}" < database/setup.sql'
        
        subprocess.run(command, shell=True)
        
        print("\nDatabase setup completed successfully!")
        print("You can now run the application with: python app.py")
        
    except Exception as e:
        print(f"Error setting up database: {e}")
        return False
    
    return True

if __name__ == "__main__":
    setup_database()
