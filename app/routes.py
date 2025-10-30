from werkzeug.security import check_password_hash, generate_password_hash
from flask import render_template, redirect, request, flash, abort
from flask_login import login_user, current_user, login_required
from flask_mail import Message
import random

from app import app, db, mail
from app.models import User, Pet, Opinion


@app.route("/")
def welcome():
    return render_template("welcome.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/help")
def help():
    return render_template("help.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        if email:
            code = random.randint(10000, 99999)
            send_email(code, [email])
            return redirect(f"/verification?email={ email }&code={ generate_password_hash(str(code)) }")
        else:
            flash("Пожалуйста, заполните все поля")

    return render_template("register.html")


@app.route("/verification", methods=['GET', 'POST'])
def verification():
    if request.method == "POST":
        email     = request.args.get('email')
        code      = request.args.get('code')
        form_code = request.form.get('code')
        password  = request.form.get('password')
        password2 = request.form.get('password2')

        if not (code and password and password2): flash('Пожалуйста, заполните все поля')
        elif password != password2: flash("Пароли не совпадают")
        elif not(check_password_hash(code, form_code)): flash("Коды не совпадают")
        else:
            hash = generate_password_hash(password)

            old_user     = User.query.filter_by(email=email).first()
            current_user = old_user if old_user else User(email=email, password=hash)

            db.session.add(current_user)
            db.session.commit()
            login_user(current_user)

            return redirect("/pet_list")
    
    return render_template("verification.html")


@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email    = request.form.get('email')
        password = request.form.get('password')

        if email and password:
            user = User.query.filter_by(email=email).first()

            if user and check_password_hash(user.password, password):
                login_user(user)
                return redirect("/pet_list")
            else:
                flash("Неверный пароль")
        else:
            flash("Пожалуйста, заполните все поля")

    return render_template("login.html")


# MAIN MENU
@app.route("/pet_list")
@login_required
def pet_list():
    return render_template("pet_list.html", pets=current_user.pets.all(), user_id=current_user.id)


@app.route("/search", methods=["GET", "POST"])
@login_required
def search():
    if not(current_user.role == "vet" or current_user.role == "host"): return abort(403)
    if request.method == "POST": return redirect(f"/pet{ request.form.get('search') }")

    return render_template("search.html")


@app.route("/profile")
@login_required
def profile():
    return redirect(f"/user{ current_user.id }")


@app.route("/user<int:user_id>/", methods=["GET", "POST"])
@login_required
def user(user_id):
    user = User.query.get(user_id)
    if not(user): return abort(404)
    if not(current_user == user or current_user.role == "host"):
        return abort(403)

    if request.method == "POST":
        surname = request.form.get("surname")
        name = request.form.get("name")
        phone = request.form.get("phone")

        if surname: user.surname = surname
        if name: user.name = name
        if phone: user.phone = phone

        if current_user.role == "host":
            user.role = request.form.get("role")

        db.session.add(user)
        db.session.commit()

    return render_template('profile.html', user=user, current_user=current_user)
# MAIN MENU


# PETS
@app.route("/add_pet")
@login_required
def add_pet():
    user = User.query.get(request.args.get("u"))

    if not(current_user == user or current_user.role == "host"):
        return abort(403)
    
    db.session.add(Pet(owner_id=user.id))
    db.session.commit()

    return redirect("/pet_list")


@app.route("/pet<int:pet_id>/")
@login_required
def pet(pet_id):
    return redirect(f"/pet{ pet_id }/info")


@app.route("/pet<int:pet_id>/info", methods=["GET", "POST"])
@login_required
def pet_info(pet_id):
    pet = Pet.query.get(pet_id)
    if not(pet): return abort(404)

    if pet.owner != current_user and not(current_user.role == "vet" or current_user.role == "host"): return abort(403)

    if request.method == "POST" and (pet.owner == current_user or current_user.role == "host"):
        name  = request.form.get("name")
        birth = request.form.get("birth")

        if name: pet.name = name
        if birth: pet.birth = birth

        db.session.add(pet)
        db.session.commit()


    return render_template("pet_info.html", pet=pet)


@app.route("/pet<int:pet_id>/owner")
@login_required
def pet_owner(pet_id):
    pet = Pet.query.get(pet_id)
    if not(pet): return abort(404)
    if pet.owner != current_user and not(current_user.role == "vet" or current_user.role == "host"): return abort(403)

    return render_template("pet_owner.html", owner=pet.owner)


@app.route("/pet<int:pet_id>/opinion_list")
@login_required
def opinion_list(pet_id):
    pet = Pet.query.get(pet_id)
    if not(pet): return abort(404)
    if pet.owner != current_user and not(current_user.role == "vet" or current_user.role == "host"): return abort(403)

    return render_template("opinion_list.html", opinions=pet.opinions.all(), pet_id=pet_id)
# PETS


# OPINIONS
@app.route("/add_opinion")
@login_required
def add_opinion():
    if not(current_user.role == "vet" or current_user.role == "host"):
        return abort(403)

    pet_id = request.args.get("p")
    db.session.add(Opinion(pet_id=pet_id))
    db.session.commit()

    return redirect(f"/pet{ pet_id }/opinion_list")


@app.route('/opinion<int:opinion_id>/', methods=['GET', 'POST'])
@login_required
def opinion(opinion_id):
    opinion = Opinion.query.get(opinion_id)
    if not(opinion): return abort(404)

    if not(current_user.pets.filter_by(id=opinion.pet_id).first()) and not(current_user.role == "vet" or current_user.role == "host"):
        return abort(403)

    if request.method == "POST":
        if current_user.role == "vet" or current_user.role == "host":
            name    = request.form.get("name")
            date    = request.form.get("date")
            content = request.form.get("content")
            healing = request.form.get("healing")
            comment = request.form.get("comment")

            if name: opinion.name = name
            if date: opinion.date = date
            if content: opinion.content = content
            if healing: opinion.healing = healing
            if comment: opinion.comment = comment
            
            db.session.add(opinion)
            db.session.commit()
    
    return render_template('opinion.html', opinion=opinion)
# OPINIONS


@app.after_request
def redirect2signin(response):
    if response.status_code == 401:
        return redirect("/login")
    return response


@app.errorhandler(403)
def forbidden(error):
    return render_template("forbidden.html"), 403


@app.errorhandler(404)
def not_found(error):
    return render_template("not_found.html"), 404


def send_email(code, recipients):
    with mail.connect() as connection:
        message = Message(subject="Подтвердите email", recipients=recipients, html=render_template("mail.html", code=code))
        mail.send(message)
