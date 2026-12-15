import sys
sys.path.insert(0,'db/')
import os
from flask import Flask,render_template,request,redirect,url_for,session,flash
from dbhelper import *

upload_folder:str = "static/img"
app:any = Flask(__name__)
app.config['UPLOAD_FOLDER']=upload_folder
app.secret_key = 'b2867957d12b41a883ebacef4153462b'



@app.after_request
def after_request(response:any)->any:
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response



def login_required(f:any)->any:
    def wrapper(*args,**kwargs):
        if not session.get('email'):
            print('INVALID USER')
            return redirect(url_for('index'))
        return f(*args,**kwargs)
    wrapper.__name__ = f.__name__
    return wrapper



@app.route("/save",methods=['POST','GET'])
@login_required
def save()->any:
    file:any = request.files.get('webcam')
    idno:str = (request.args.get('idno') or '').strip()
    lastname:str = request.args.get('lastname')
    firstname:str = request.args.get('firstname')
    course:str = request.args.get('course')
    level:str = request.args.get('level')
    if not file or not idno.isalnum():
        return 'Invalid data (IDNO: letters and numbers only).',400
    if len(getrecord('students',idno=idno))>0:
        return 'IDNO '+idno+' already exists.',409
    filename:str = upload_folder+"/"+idno+".png"
    file.save(filename)
    ok:bool = addrecord('students',idno=idno,lastname=lastname,firstname=firstname,
    course=course,level=level,image=filename)
    if not ok:
        return 'The record could not be saved.',500
  
    return 'OK',200



@app.route("/savenocam",methods=['POST'])
@login_required
def savenocam()->None:
    flag:str = request.form.get('flag','0')
    file:any = request.files.get('imageupload')
    idno:str = request.form.get('idno','').strip()
    lastname:str = request.form.get('lastname','').strip()
    firstname:str = request.form.get('firstname','').strip()
    course:str = request.form.get('course','').strip()
    level:str = request.form.get('level','').strip()


    if not idno.isalnum() or not lastname or not firstname or not course or not level:
        flash('Please fill in all the fields. (IDNO: letters and numbers only)')
        return redirect(url_for('main'))

    filename:str = ''
    if file and file.filename:
        ext:str = file.filename.rsplit('.',1)[-1].lower() if '.' in file.filename else ''
        if ext not in ('png','jpg','jpeg','gif','webp'):
            flash('Picture must be a png, jpg, gif or webp file.')
            return redirect(url_for('main'))
        filename = upload_folder+"/"+idno+"."+ext

    if flag=="0":
        if len(getrecord('students',idno=idno))>0:
            flash('IDNO '+idno+' already exists.')
            return redirect(url_for('main'))
        if filename:
            file.save(filename)
        ok:bool = addrecord('students',idno=idno,lastname=lastname,firstname=firstname,
        course=course,level=level,image=filename)
    else:
        old:list = getrecord('students',idno=idno)
        if len(old)==0:
            flash('IDNO '+idno+' was not found.')
            return redirect(url_for('main'))
        if filename:
            file.save(filename)
            
            oldimage:str = old[0]['image'] or ''
            if oldimage and oldimage!=filename and os.path.exists(oldimage):
                os.remove(oldimage)
            ok:bool = updaterecord('students',idno=idno,lastname=lastname,firstname=firstname,
            course=course,level=level,image=filename)
        else:
            
            ok:bool = updaterecord('students',idno=idno,lastname=lastname,firstname=firstname,
            course=course,level=level)
    return redirect(url_for('main'))


@app.route("/register")
@login_required
def register()->None:
    return render_template('register.html')


@app.route("/")
def index()->None:
    if session.get('email'):
        return redirect(url_for('main'))
    return render_template('index.html')


@app.route("/userlogin",methods=['POST'])
def userlogin()->None:
    email:str = request.form['email'].strip()
    password:str = request.form['password']
    user:list = getrecord('users',email=email,password=password)
    if len(user)>0:
        print('LOGIN SUCCESS')
        session['email'] = email
        return redirect(url_for('main'))
    else:
        print('LOGIN FAILED')
        flash('LOGIN FAILED !!! Wrong e-mail or password.')
        return redirect(url_for('index'))


@app.route("/logout")
def logout()->None:
    session['email'] = None
    session.clear()
    print('LOGGED OUT')
    return redirect(url_for('index'))


@app.route("/main")
@login_required
def main()->None:
    students:list = getall('students')
    return render_template('main.html',students=students)


@app.route("/checker")
@login_required
def checker()->None:
    return render_template('checker.html',students=[])


@app.route("/checkstudent")
@login_required
def checkstudent()->None:
    idno:str = (request.args.get('idno') or '').strip()
    if '/student/' in idno:
        idno = idno.rstrip('/').rsplit('/student/', 1)[-1]
    students:list = getrecord('students',idno=idno) if idno else []
    return render_template('checker.html',students=students,searched_idno=idno)


@app.route("/delete/<idno>",methods=['POST'])
@login_required
def delete(idno:str)->None:
    import os
    rec:list = getrecord('students',idno=idno)
    deleterecord('students',idno=idno)
    if rec and rec[0]['image'] and os.path.exists(rec[0]['image']):
        os.remove(rec[0]['image'])
    return redirect(url_for('main'))


@app.route("/student/<idno>")
def student_profile(idno:str)->None:
    rec:list = getrecord('students',idno=idno)
    if not rec:
        return render_template('student_qr.html',student=None),404
    return render_template('student_qr.html',student=rec[0])


if __name__=="__main__":
    app.run(host="0.0.0.0",debug=True)
