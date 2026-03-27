from flask import Flask, render_template, request, jsonify,redirect, url_for
import numpy as np
import os
from flask_mysqldb import MySQL,MySQLdb
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split



UPLOAD_FOLDER = './static/images'
app=Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'fraudbankpayment'
path = os.getenv("PATH")
mysql = MySQL(app)



@app.route('/')
def Home():
    return render_template("index.html")



### Home page Link redirection
@app.route('/homepage',methods = ['GET','POST'])
def Homepageredirection():
    if request.method == 'POST':
        button = request.form['Submit']
        if button == 'LOGIN':
            return render_template("Home.html")


@app.route("/homepageredirection",methods = ['GET','POST'])
def option():
     button_clicked = request.form['Submit']
     if button_clicked == 'New User Registration':
          return redirect(url_for('register'))
     elif button_clicked == 'User Login':
          return redirect(url_for('user_login'))
     elif button_clicked == 'View Graphical':
         return render_template('graphanalysis.html')
     

@app.route("/registration")
def register():
     return render_template("register.html")

@app.route("/userlogin")
def user_login():
     return render_template("login.html")



### REGISTER A NEW USER
@app.route("/registration",methods=['GET','POST'])
def newuser():
     if request.method == 'POST':
          userid = request.form['textfield']
          name = request.form['textfield2']
          area = request.form['select']
          gender = request.form['RadioGroup1']
          mobile = request.form['textfield5']
          email = request.form['textfiel6']
          password = request.form['textfield7']
          
          try :
            sqlstr = '''insert into newuser(userid,name,area,gender,mobile,email,password) values(%s,%s,%s,%s,%s,%s,%s)'''
            print(sqlstr)   
            cursor = mysql.connection.cursor()
            cursor.execute(sqlstr,(userid,name,area,gender,mobile,email,password))
            mysql.connection.commit()
            cursor.close()     
          except Exception as ex:
            print (ex)
     return "register successfully"






### USER LOGIN WITH THEIR CREDENTIALS
@app.route("/userlogin",methods=['GET','POST'])
def adminlogin():
     admin_name = request.form['textfield']
     admin_pass = request.form['textfield2']
     try:
          sqlstr = '''select * from newuser where name=%s and password=%s'''
          print(sqlstr)   
          cursor = mysql.connection.cursor()
          cursor.execute(sqlstr,(admin_name,admin_pass))
          print(admin_name)
          print(admin_pass)
          cursor.close()
          msg = ""
          if cursor.rowcount == 0 :
               msg = 0 
          else:
               msg = 1  
     except Exception as ex:
          print (ex)
     if msg==1:
          return render_template("fraudinput.html")
     else:
          return "something wrong........."







### fraud bank detection
@app.route("/heartprediction",methods = ['GET','POST'])
def heart():
    if request.method == 'POST':
        dataset = pd.read_csv("banktransactions.csv")
        x = dataset.iloc[:,:-1].values 
        y = dataset.iloc[:,-1].values 
        print("x=",x)
        print("y=",y)
        from sklearn.model_selection import train_test_split 
        x_train,x_test,y_train,y_test = train_test_split(x ,y, test_size = 0.25 ,random_state = 0)
        #printing the spliited dataset
        print("x_train=",x_train)
        print("x_test=",x_test)
        print("y_train=",y_train)
        print("y_test=",y_test)
        from sklearn.neighbors import KNeighborsClassifier
        knn = KNeighborsClassifier(n_neighbors = 5, metric = 'euclidean' , p = 2)
        knn.fit(x_train, y_train)
        print('K NEAREST NEIGHBOUR ACCURACY LEVEL:', knn.score(x_train, y_train))
        Y_predict=knn.predict(x_test) # predicted output
        print(Y_predict)
        ### READING INPUT
        accno = request.form['textfield']
        age      = request.form['select']
        gender    = request.form['radiobutton']
        if gender == 'Male':
            gender = 0
        else:
            gender = 1
        post = request.form['textfield4']
        merchant     = request.form['textfield5']
        zipmerchant     = request.form['textfield6']
        categ     = request.form['textfield7']
        amt     = request.form['textfield8']
        
        knn = knn.predict([[accno,age,gender,post,merchant,zipmerchant,categ,amt]])
        print(knn)
        if knn == 0:
            a = "Not Fraud Detected"
        else:
            a = "Fraud Detected"
        
        return render_template("fraudoutput.html",accno=accno,age=age,gender=gender,post=post,merchant=merchant,zipmerchant=zipmerchant,categ=categ,amt=amt,OUTPUT = a)
    return render_template("fraudinput.html")








if __name__=="__main__":
    app.run(debug=True)
