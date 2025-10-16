import json
import pymysql

DB_HOST = "usercruddb.c5gewyk0c09n.ap-southeast-1.rds.amazonaws.com"
DB_USER = "admin"
DB_PASSWORD = "1558679100860943"   
DB_NAME = "usersdata"            

def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )


def create_user(event, context):
    try:
        body = json.loads(event["body"])
        email = body["email"]
        first_name = body["first_name"]
        last_name = body["last_name"]
        password = body["password"]

        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    first_name VARCHAR(100),
                    last_name VARCHAR(100),
                    password VARCHAR(255)
                ) ENGINE=InnoDB;
            """)


            sql = "INSERT INTO users (email, first_name, last_name, password) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (email, first_name, last_name, password))
            conn.commit()

        return {
            "statusCode": 201,
            "body": json.dumps({"message": "User created successfully"})
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }


def get_user(event, context):
    try:
        email = event["pathParameters"]["email"]
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            result = cursor.fetchone()

        if result:
            return {"statusCode": 200, "body": json.dumps(result)}
        else:
            return {"statusCode": 404, "body": json.dumps({"message": "User not found"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}


def update_user(event, context):
    try:
        email = event["pathParameters"]["email"]
        body = json.loads(event["body"])

        conn = get_connection()
        with conn.cursor() as cursor:
            sql = """UPDATE users SET 
                        first_name = %s, 
                        last_name = %s, 
                        password = %s 
                     WHERE email = %s"""
            cursor.execute(sql, (
                body.get("first_name"),
                body.get("last_name"),
                body.get("password"),
                email
            ))
            conn.commit()

        return {"statusCode": 200, "body": json.dumps({"message": "User updated successfully"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}


def delete_user(event, context):
    try:
        email = event["pathParameters"]["email"]
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM users WHERE email = %s", (email,))
            conn.commit()

        return {"statusCode": 200, "body": json.dumps({"message": "User deleted successfully"})}
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
