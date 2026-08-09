from flask import Flask, jsonify, request, send_from_directory
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__, static_folder="../frontend")


# ---------------- DATABASE CONNECTION ----------------

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "airportdb"),
        user=os.getenv("DB_USER", "airport"),
        password=os.getenv("DB_PASSWORD", "airport123"),
        port=os.getenv("DB_PORT", "5432")
    )


# ---------------- DATABASE INITIALIZATION ----------------

def initialize_database():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS aircraft (
                id SERIAL PRIMARY KEY,
                flight_number VARCHAR(20) NOT NULL,
                aircraft_type VARCHAR(50) NOT NULL,
                status VARCHAR(30) NOT NULL,
                gate VARCHAR(20),
                runway VARCHAR(20)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS runways (
                id SERIAL PRIMARY KEY,
                runway_number VARCHAR(20) NOT NULL UNIQUE,
                status VARCHAR(30) NOT NULL,
                aircraft VARCHAR(20)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id SERIAL PRIMARY KEY,
                message TEXT NOT NULL,
                severity VARCHAR(20) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Insert initial runway data only if table is empty
        cursor.execute("SELECT COUNT(*) FROM runways")
        runway_count = cursor.fetchone()[0]

        if runway_count == 0:
            cursor.execute("""
                INSERT INTO runways
                (runway_number, status, aircraft)
                VALUES
                ('09/27', 'Available', NULL),
                ('18/36', 'Occupied', 'AI101'),
                ('14/32', 'Maintenance', NULL)
            """)

        # Insert initial aircraft data only if table is empty
        cursor.execute("SELECT COUNT(*) FROM aircraft")
        aircraft_count = cursor.fetchone()[0]

        if aircraft_count == 0:
            cursor.execute("""
                INSERT INTO aircraft
                (flight_number, aircraft_type, status, gate, runway)
                VALUES
                ('AI101', 'Airbus A320', 'Taxiing', 'G12', '18/36'),
                ('6E205', 'Airbus A321', 'Parked', 'G08', NULL),
                ('SG450', 'Boeing 737', 'Ready', 'G15', NULL)
            """)

        conn.commit()
        cursor.close()
        conn.close()

        print("Database initialized successfully.")

    except Exception as e:
        print("Database initialization error:", e)


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return send_from_directory("../frontend", "index.html")


# ---------------- DASHBOARD DATA ----------------

@app.route("/api/dashboard", methods=["GET"])
def dashboard():

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("SELECT COUNT(*) AS count FROM aircraft")
        aircraft_count = cursor.fetchone()["count"]

        cursor.execute("""
            SELECT COUNT(*) AS count
            FROM runways
            WHERE status = 'Available'
        """)
        available_runways = cursor.fetchone()["count"]

        cursor.execute("""
            SELECT COUNT(*) AS count
            FROM alerts
            WHERE severity IN ('High', 'Critical')
        """)
        active_alerts = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM runways")
        total_runways = cursor.fetchone()["count"]

        cursor.close()
        conn.close()

        return jsonify({
            "aircraft": aircraft_count,
            "available_runways": available_runways,
            "active_alerts": active_alerts,
            "total_runways": total_runways
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- AIRCRAFT ----------------

@app.route("/api/aircraft", methods=["GET"])
def get_aircraft():

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT *
            FROM aircraft
            ORDER BY id DESC
        """)

        aircraft = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(aircraft)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/aircraft", methods=["POST"])
def add_aircraft():

    data = request.get_json()

    flight_number = data.get("flight_number")
    aircraft_type = data.get("aircraft_type")
    status = data.get("status")
    gate = data.get("gate")
    runway = data.get("runway")

    if not flight_number or not aircraft_type or not status:
        return jsonify({
            "error": "Flight number, aircraft type and status are required"
        }), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO aircraft
            (flight_number, aircraft_type, status, gate, runway)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            flight_number,
            aircraft_type,
            status,
            gate,
            runway
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "message": "Aircraft added successfully"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- RUNWAYS ----------------

@app.route("/api/runways", methods=["GET"])
def get_runways():

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT *
            FROM runways
            ORDER BY id
        """)

        runways = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(runways)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/runways/<int:runway_id>", methods=["PUT"])
def update_runway(runway_id):

    data = request.get_json()

    status = data.get("status")
    aircraft = data.get("aircraft")

    if not status:
        return jsonify({
            "error": "Runway status is required"
        }), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE runways
            SET status = %s,
                aircraft = %s
            WHERE id = %s
        """, (
            status,
            aircraft,
            runway_id
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "message": "Runway updated successfully"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- SAFETY ALERTS ----------------

@app.route("/api/alerts", methods=["GET"])
def get_alerts():

    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        cursor.execute("""
            SELECT *
            FROM alerts
            ORDER BY created_at DESC
        """)

        alerts = cursor.fetchall()

        cursor.close()
        conn.close()

        return jsonify(alerts)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/alerts", methods=["POST"])
def create_alert():

    data = request.get_json()

    message = data.get("message")
    severity = data.get("severity", "Medium")

    if not message:
        return jsonify({
            "error": "Alert message is required"
        }), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO alerts
            (message, severity)
            VALUES (%s, %s)
        """, (
            message,
            severity
        ))

        conn.commit()

        cursor.close()
        conn.close()

        return jsonify({
            "message": "Safety alert created successfully"
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- HEALTH CHECK ----------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "running",
        "application": "Airport Runway Safety Platform"
    })


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    initialize_database()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )