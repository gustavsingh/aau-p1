import os
from flask import Flask, request, Response, render_template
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

    def get_data(self, id, batch=False):
        data = db.session.get(Data, id)
        return data

    def insert_data(self):
        
        return

db_handler = DBHandler()

with app.app_context():
    db.create_all()

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/api/data/get')
def get_data():
    if not request.method == 'GET':
        return Response('<p>400 Bad Request</p>', status=400)

    data = None

    with app.app_context():
        data = db_handler.get_data(1)

    return Response(f'<p>{data.timestamp}</p>', status=200)

@app.route('/api/data/post')
def post_data():
    if not request.method == 'POST':
        return Response('<p>400 Bad Request</p>', status=400)
    
app.run(port=4444, debug=True)