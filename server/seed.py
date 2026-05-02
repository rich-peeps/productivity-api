from faker import Faker
from random import randint

from app import app
from config import db
from models import User, Note

fake = Faker()

with app.app_context():
    print("Deleting existing data...")
    Note.query.delete()
    User.query.delete()
    db.session.commit()

    print("Creating users...")
    users = []
    for i in range(3):
        username = f"user{i+1}"
        user = User(username=username)
        user.password_hash = "password"  # all test users share this password
        users.append(user)

    db.session.add_all(users)
    db.session.commit()

    print("Creating notes...")
    notes = []
    for user in users:
        for _ in range(5):
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=3),
                user_id=user.id,
            )
            notes.append(note)

    db.session.add_all(notes)
    db.session.commit()
    print("Seeding complete.")
