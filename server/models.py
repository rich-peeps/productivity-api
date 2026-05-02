from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import validates
from marshmallow import Schema, fields

from config import db, bcrypt

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, unique=True, nullable=False)
    _password_hash = db.Column(db.String, nullable=False)
    notes = db.relationship("Note", back_populates="user", cascade="all, delete-orphan")

    @hybrid_property
    def password_hash(self):
        raise AttributeError("Password hashes may not be viewed.")

    @password_hash.setter
    def password_hash(self, password):
        pw_hash = bcrypt.generate_password_hash(password).decode("utf-8")
        self._password_hash = pw_hash

    def authenticate(self, password):
        return bcrypt.check_password_hash(self._password_hash, password)

    @validates("username")
    def validate_username(self, key, value):
        if not value or not value.strip():
            raise ValueError("Username is required.")
        return value.strip()

    def __repr__(self):
        return f"<User {self.username} ({self.id})>"

class Note(db.Model):
    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    content = db.Column(db.String, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", back_populates="notes")

    @validates("title")
    def validate_title(self, key, value):
        if not value or not value.strip():
            raise ValueError("Title is required.")
        return value.strip()

    @validates("content")
    def validate_content(self, key, value):
        if not value or not value.strip():
            raise ValueError("Content is required.")
        return value

    def __repr__(self):
        return f"<Note {self.id}: {self.title}>"

class UserSchema(Schema):
    id = fields.Int()
    username = fields.String()

class NoteSchema(Schema):
    id = fields.Int()
    title = fields.String()
    content = fields.String()
    user = fields.Nested(UserSchema)