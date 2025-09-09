from flask import Blueprint, render_template, session, redirect, url_for

auth = Blueprint('auth', __name__)

@auth.route("/login", methods=["GET", "POST"])
def login():
    # if GET → render login page
    # if POST → validate credentials, set session
    return render_template("login.html")

@auth.route("/logout")
def logout():
    # Clear session
    session.clear()
    # Redirect to login route
    return redirect(url_for("auth.login"))