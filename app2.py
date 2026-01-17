from flask import Flask, redirect,render_template,session,request
from werkzeug.security import check_password_hash,generate_password_hash
from bson.objectid import ObjectId
import pymongo

app=Flask(__name__)
app.secret_key="secret123"

# --------------------
# MONGODB SETUP
# --------------------

client=pymongo.MongoClient("mongodb://localhost:27017/")
db=client["mydb"]
users=db["users"]


@app.route('/')
def home():
    return redirect("/login")


# REGISTER ROUTE------------

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=="POST":
        username=request.form['username']
        password=generate_password_hash(request.form['password'])

        # check if exist
        if users.find_one({"username":username}):
            return render_template("register.html",error="Username already exists")
        
        users.insert_one({"username":username,"password":password})
        return redirect("/login")
    
    return render_template("register.html")


# LOGIN ROUTE-----------

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']

        user = users.find_one({"username": username})

        if user and check_password_hash(user['password'], password):
            session['user'] = username
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid credentials")
    
    return render_template("login.html")



# LOGOUT ROUTE-----------------

@app.route('/logout')
def logout():
    session.pop('user',None)
    return redirect("/login")


# DASHBOARD + READ

@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        return redirect("/login")
    
    all_users=list(users.find())
    return render_template("dashboard.html",users=all_users)


# CREATE---------------------------

@app.route('/create',methods=['POST'])
def create_user():
    if "user" not in session:
        return redirect("/login")
    
    username=request.form['username']
    password=generate_password_hash(request.form['password'])

    users.insert_one({"username":username,"password":password})
    return redirect('/dashboard')


# UPDATE USER----------------------

@app.route('/edit/<id>',methods=['GET','POST'])
def edit_user(id):
    if "user" not in session:
        return redirect("/login")
    
    user=users.find_one({"_id":ObjectId(id)})

    if request.method=="POST":
        new_username=request.form['username']
        users.update_one({"_id":ObjectId(id)},{"$set":{"username":new_username}})
        return redirect("/dashboard")
    
    return render_template("edit.html",user=user)

# DELETE USER---------------------------

@app.route('/delete/<id>')
def delete_user(id):
    if "user" not in session:
        return redirect("/login")
    
    users.delete_one({"_id":ObjectId(id)})
    return redirect("/dashboard")

if __name__=='__main__':
    app.run(debug=True)
