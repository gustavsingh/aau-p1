import os
from datetime import datetime
from flask import Flask, request, Response, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'db.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path.replace('\\', '/')

db = SQLAlchemy(app)

class Data(db.Model):
    __tablename__ = 'data'
    id = db.Column(db.Integer, primary_key=True)  
    temperature = db.Column(db.Integer)
    air_humidity = db.Column(db.Integer)
    soil_moisture = db.Column(db.Integer)
    timestamp = db.Column(db.Text)
    device = db.Column(db.Integer)

class DBHandler():
    def __init__(self):
        return

    def get_data(self, id, batch=False) -> Data:
        data = None
        if not batch:
            data = db.session.get(Data, id)
        
        
        return data

    def insert_data(self, temperature, air_humidity, soil_moisture, timestamp, device) -> int:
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

db_handler = DBHandler()

with app.app_context():
    db.create_all()

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/api/data/get', methods=['GET'])
def get_data():
    if not request.is_json:
        return Response('<p>400<br>Bad Request</p>', status=400)

    id = request.get_json().get('id')

    data = None

    with app.app_context():
        try:
            data = db_handler.get_data(id)
        except Exception as e:
            return Response(f'<p>500<br>Internal Server Error</p>', status=500)
        if data is None:
            return Response(f'<p>404<br>Data Not Found</p>')

    print(data.id, data.temperature, data.air_humidity, data.soil_moisture, data.timestamp, data.device)

    return jsonify({
        'id': data.id,
        'temperature': data.temperature,
        'air_humidity': data.air_humidity,
        'soil_moisture': data.soil_moisture,
        'timestamp': data.timestamp,
        'device': data.device,
    }), 200

@app.route('/api/data/post', methods=['POST'])
def post_data():
    if not request.is_json:
        return Response('<p>400<br>Bad Request</p>', status=400)
    

    data = request.get_json()
    with app.app_context():
        inserted_id = db_handler.insert_data(
            temperature=data['temperature'],
            air_humidity=data['air_humidity'],
            soil_moisture=data['soil_moisture'],
            timestamp=datetime.now().isoformat(),
            device=data['device']
        )

        print(f"Inserted data with ID: {inserted_id}")

    return jsonify(data), 200

    
    
app.run(port=4444, debug=True)