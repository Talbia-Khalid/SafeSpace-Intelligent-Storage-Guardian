import sqlite3
import json
import sys
from pathlib import Path
from datetime import datetime

from sklearn.ensemble import IsolationForest


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "safespace.db"

MIN_RECORDS = 10


def connect_database():
    return sqlite3.connect(DB_PATH)


def prepare_database(connection):

    connection.execute("""
        CREATE TABLE IF NOT EXISTS ai_findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            storage_record_id INTEGER UNIQUE,
            is_anomaly INTEGER,
            anomaly_score REAL,
            explanation TEXT,
            analyzed_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()


def load_storage_history(connection):

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, used_storage, usage_percentage, recorded_at
        FROM storage_history
        ORDER BY id ASC
    """)

    return cursor.fetchall()


def explain_anomaly(usage, growth, average_growth):

    if growth > average_growth * 3 and growth > 0:
        return (
            "Unusual storage growth detected. "
            "Storage increased much faster than its usual pattern. "
            "Investigate recent storage changes."
        )

    if usage > 90:
        return (
            "Storage usage is unusually high. "
            "The system is approaching its storage capacity."
        )

    return (
        "The storage reading differs from the learned behaviour. "
        "Review recent storage changes to understand the cause."
    )


def run_analysis():

    connection = connect_database()

    try:

        prepare_database(connection)

        records = load_storage_history(connection)

        total_records = len(records)

        if total_records < MIN_RECORDS:

            return {
                "status": "insufficient_data",
                "message": "At least 10 storage records are required.",
                "records": total_records,
                "anomalies": []
            }

        features = []
        growth_values = []

        previous_used = None

        for record in records:

            record_id, used, percentage, recorded_at = record

            used_gb = used / (1024 ** 3)

            if previous_used is None:
                growth = 0
            else:
                growth = (used - previous_used) / (1024 ** 3)

            features.append([
                float(percentage),
                float(used_gb),
                float(growth),
            ])

            growth_values.append(growth)

            previous_used = used

        model = IsolationForest(
            n_estimators=150,
            contamination=0.10,
            random_state=42
        )

        predictions = model.fit_predict(features)

        scores = model.decision_function(features)

        average_growth = sum(
            abs(value) for value in growth_values
        ) / len(growth_values)

        anomalies = []
        observations = []

        for index, record in enumerate(records):

            record_id, used, percentage, recorded_at = record

            is_anomaly = predictions[index] == -1

            explanation = (
                explain_anomaly(
                    percentage,
                    growth_values[index],
                    average_growth
                )
                if is_anomaly
                else "Storage behaviour is within the learned normal pattern."
            )

            connection.execute("""
                INSERT INTO ai_findings
                (storage_record_id, is_anomaly, anomaly_score, explanation)
                VALUES (?, ?, ?, ?)

                ON CONFLICT(storage_record_id)
                DO UPDATE SET
                    is_anomaly = excluded.is_anomaly,
                    anomaly_score = excluded.anomaly_score,
                    explanation = excluded.explanation,
                    analyzed_at = CURRENT_TIMESTAMP
            """, (
                record_id,
                int(is_anomaly),
                float(scores[index]),
                explanation
            ))

            observations.append({
                "record_id": record_id,
                "usage": round(percentage, 2),
                "date": recorded_at,
                "is_anomaly": bool(is_anomaly)
            })

            if is_anomaly:

                anomalies.append({
                    "record_id": record_id,
                    "usage": round(percentage, 2),
                    "used_gb": round(used / (1024 ** 3), 2),
                    "growth_gb": round(growth_values[index], 3),
                    "date": recorded_at,
                    "score": round(float(scores[index]), 4),
                    "explanation": explanation
                })

        connection.commit()

        latest = records[-1]
        latest_anomaly = predictions[-1] == -1

        return {
            "status": "trained",
            "model": "Isolation Forest",
            "records": total_records,
            "anomaly_count": len(anomalies),
            "latest_status": (
                "ANOMALY DETECTED"
                if latest_anomaly
                else "NORMAL BEHAVIOUR"
            ),
            "latest_usage": round(latest[2], 2),
            "latest_date": latest[3],
            "observations": observations,
            "anomalies": anomalies[-10:][::-1]
        }

    finally:
        connection.close()


if __name__ == "__main__":

    try:

        result = run_analysis()

        if "--json" in sys.argv:
            print(json.dumps(result))

        else:

            print("\n========== SAFESPACE AI GUARDIAN ==========")

            print("Model: Isolation Forest")
            print("Status:", result["status"])
            print("Historical Records:", result["records"])

            if result["status"] == "trained":

                print("Anomalies Detected:", result["anomaly_count"])
                print("Latest Reading:", result["latest_status"])

                for item in result["anomalies"]:

                    print("\nRecord:", item["record_id"])
                    print("Usage:", item["usage"], "%")
                    print("Date:", item["date"])
                    print("Explanation:", item["explanation"])

            else:
                print(result["message"])

            print("\n===========================================")

    except Exception as error:

        if "--json" in sys.argv:
            print(json.dumps({
                "status": "error",
                "message": str(error)
            }))
        else:
            print("AI Guardian Error:", error)
