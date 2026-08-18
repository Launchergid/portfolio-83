from flask import Flask, render_template, redirect, url_for
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from sqlalchemy import Integer, String
from dotenv import load_dotenv
import os

load_dotenv(".env")
app = Flask(__name__)
Bootstrap5(app)
app.config['SECRET_KEY'] = os.getenv("APP_CONFIG")


class Base(DeclarativeBase):
    pass
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("SQL_CONFIG")
db = SQLAlchemy(model_class=Base)
db.init_app(app)

class Project(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    text: Mapped[str] = mapped_column(String(250), nullable=False)

with app.app_context():
    db.create_all()

class AddForm(FlaskForm):
    name = StringField("Project URL(GITHUB)", validators=[DataRequired()])
    text = StringField("Project description", validators=[DataRequired()])
    submit = SubmitField("Add Project")

@app.route("/")
def main_page():
    result = db.session.execute(db.select(Project))
    posts = result.scalars().all()
    return render_template("index.html", all_posts = posts)

@app.route("/add", methods=["GET", "POST"])
def add():
    form = AddForm()
    result = db.session.execute(db.select(Project))
    posts = result.scalars().all()
    if form.validate_on_submit():
        project = Project(
            url = form.name.data,
            text = form.text.data,
        )

        db.session.add(project)
        db.session.commit()

        return redirect (url_for("main_page"))
    return render_template("index.html", form=form, all_posts=posts)

if __name__ == "__main__":
    app.run(debug=True)