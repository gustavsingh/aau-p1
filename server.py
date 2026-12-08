import os
from datetime import datetime, timedelta
from flask import Flask, request, Response, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'db.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path.replace('\\', '/')

db = SQLAlchemy(app)

# Database Model for Sensor Data
class Data(db.Model):
    __tablename__ = 'data'
    id = db.Column(db.Integer, primary_key=True)  
    temperature = db.Column(db.Integer)
    air_humidity = db.Column(db.Integer)
    soil_moisture = db.Column(db.Integer)
    timestamp = db.Column(db.Text)
    device = db.Column(db.Text)

# Database Handler for SQL Data Operations
class DBHandler():
    @staticmethod
    def get_data_by_id(id):
        return db.session.get(Data, id)

    @staticmethod
    def get_all_data():
        return Data.query.all()

    @staticmethod
    def insert_data(temperature, air_humidity, soil_moisture, timestamp, device):
        data = Data(
            temperature=temperature,
            air_humidity=air_humidity,
            soil_moisture=soil_moisture,
            timestamp=timestamp,
            device=device
        )
        db.session.add(data)
        db.session.commit()
        return data.id

    @staticmethod
    def get_average_value(id, column, time_range):
        data = Data.query.filter_by(device=id).all()
        if not data:
            return None
        filtered_data = [entry for entry in data if datetime.fromisoformat(entry.timestamp) >= datetime.now() - time_range]
        values = [getattr(entry, column) for entry in filtered_data]
        return sum(values) / len(values) if values else None

# Creates DB Tables if they don't already exist
with app.app_context():
    db.create_all()

# Webserver Index Route
@app.route('/')
@app.route('/index')
def index():
    data = DBHandler.get_all_data()

    devices_data = {}
    for entry in data:
        device_id = entry.device
        if device_id not in devices_data:
            devices_data[device_id] = {
                'temperature': [],
                'air_humidity': [],
                'soil_moisture': [],
                'timestamp': []
            }
        devices_data[device_id]['temperature'].append(entry.temperature)
        devices_data[device_id]['air_humidity'].append(entry.air_humidity)
        devices_data[device_id]['soil_moisture'].append(entry.soil_moisture)
        devices_data[device_id]['timestamp'].append(entry.timestamp)

    avg_values = {}
    for device_id in devices_data:
        avg_values[device_id] = {
            column: (
                round(value, 2)
                if (value := DBHandler.get_average_value(
                    device_id, column, timedelta(hours=24)
                )) is not None
                else None
            )
            for column in ('temperature', 'air_humidity', 'soil_moisture')
        }

    return render_template('index.html', devices_data=devices_data, avg_values=avg_values)

# API Route to Get Data by ID
@app.route('/api/data/get', methods=['GET'])
def get_data():
    id = request.args.get('id', type=int)

    data = None

    try:
        data = DBHandler.get_data_by_id(id)
    except Exception as e:
        return Response('<p>500<br>Internal Server Error</p>', status=500)
    if data is None:
        return Response('<p>404<br>Data Not Found</p>', status=404)

    print(f"Retrieved data with ID: {data.id}")
    print(data.id, data.temperature, data.air_humidity, data.soil_moisture, data.timestamp, data.device)

    return jsonify({
        'id': data.id,
        'temperature': data.temperature,
        'air_humidity': data.air_humidity,
        'soil_moisture': data.soil_moisture,
        'timestamp': data.timestamp,
        'device': data.device,
    }), 200

# API Route to Insert New Data Row
@app.route('/api/data/post', methods=['POST'])
def post_data():
    if not request.is_json:
        return Response('<p>400<br>Bad Request</p>', status=400)
    
    try:
        data = request.get_json()
        inserted_id = DBHandler.insert_data(
            temperature=data['temperature'],
            air_humidity=data['humidity'],
            soil_moisture=data['soil_moisture'],
            timestamp=datetime.now().isoformat(),
            device=data['device']
        )
    except Exception as e:
        return Response('<p>500<br>Internal Server Error</p>', status=500)

    print(f"Inserted data with ID: {inserted_id}")

    return jsonify(data), 200

app.run(host='0.0.0.0', port=4444, debug=True)