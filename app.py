from flask import Flask, render_template, request, redirect
import os
from flask_sqlalchemy import SQLAlchemy

#Intialise the Flask application
app = Flask(__name__)

#Configure the SQLite database file location
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'homework.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

#Initalise the database manager
db = SQLAlchemy(app)

# =================================================================
# DATABASE MODELS
# =================================================================
#The Parent Table
class Student(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    first_name = db.Column(db.String(200), nullable=False)
    last_name = db.Column(db.String(200), nullable=False)

    #Create virtual link so Python can see homework tasks for each student
    homework_tasks = db.relationship('Homework', backref='student', lazy=True)

    def __repr__(self):
        return f'<Student {self.first_name} {self.last_name}>'

#The Child Table
class Homework(db.Model):
    id = db.Column(db.Integer, nullable=False, primary_key=True)
    task = db.Column(db.String(200), nullable = False)
    due_date = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Incomplete')

    #The foreign key to link back to Student table
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)

    def __repr__(self):
        return f'<Homework {self.id}>'

# =================================================================
# ROUTES
# =================================================================
@app.route('/')
def index():
    #Fetch all students from the database
    students = Student.query.all()

    # Send those students over to our HTML template
    return render_template('index.html', students=students)

@app.route('/add_student', methods=['POST'])
def add_student():
    #1. Get the values from teh HTML input boxes using their name attributes
    fname = request.form.get('first_name')
    lname = request.form.get('last_name')

    #2. Create a new student record
    new_student = Student(first_name=fname, last_name=lname)

    #3. Push it into the database session and save it
    db.session.add(new_student)
    db.session.commit()

    #4. Refresh page by redirecting back to the homepage
    return redirect('/')

@app.route('/add_homework', methods=['POST'])
def add_homework():
    # 1. Grab data from the HTML form input boxes
    student_id = request.form.get('student_id')
    task_name = request.form.get('task')
    due = request.form.get('due_date')

    # 2. Create the new Homework record linked to the chosen student ID
    new_homework = Homework(task=task_name, due_date=due, student_id=student_id)

    #3. Save it to the homework.db file
    db.session.add(new_homework)
    db.session.commit()

    #4. Refresh the page by redirecting back to homework page
    return redirect('/')

@app.route('/update_status/<int:homework_id>', methods=['POST'])
def update_status(homework_id):
    # 1. Look up the specific homework task in the database using its unique ID
    task = Homework.query.get_or_404(homework_id)
    
    # 2. Grab the new status string selected from the HTML dropdown menu
    new_status = request.form.get('status')
    
    # 3. Update the status column for this specific homework row
    task.status = new_status
    
    # 4. Save the changes to your homework.db file
    db.session.commit()
    
    # 5. Refresh the page to show the updated dashboard
    return redirect('/')

if __name__ ==  "__main__":
    app.run(debug=True)