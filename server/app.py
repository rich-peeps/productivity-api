from flask import request, session
from flask_restful import Resource, Api
from config import create_app, db
from models import User, Note, UserSchema, NoteSchema

app = create_app()
api = Api(app)

user_schema = UserSchema()
note_schema = NoteSchema()

def current_user_id():
    return session.get("user_id")

class Signup(Resource):
    def post(self):
        data = request.get_json() or {}
        username, password = data.get("username"), data.get("password")
        if not username or not password:
            return {"error": "Username and password required"}, 400
        try:
            user = User(username=username)
            user.password_hash = password
            db.session.add(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            # Covers uniqueness + validation
            return {"error": str(e)}, 422
        session["user_id"] = user.id
        return user_schema.dump(user), 201

class CheckSession(Resource):
    def get(self):
        uid = current_user_id()
        if not uid:
            return {"error": "Unauthorized"}, 401
        user = User.query.get(uid)
        if not user:
            return {"error": "Unauthorized"}, 401
        return user_schema.dump(user), 200

class Login(Resource):
    def post(self):
        data = request.get_json() or {}
        username, password = data.get("username"), data.get("password")
        if not username or not password:
            return {"error": "Username and password required"}, 400
        user = User.query.filter_by(username=username).first()
        if not user or not user.authenticate(password):
            return {"error": "Invalid username or password"}, 401
        session["user_id"] = user.id
        return user_schema.dump(user), 200

class Logout(Resource):
    def delete(self):
        if not current_user_id():
            return {"error": "Unauthorized"}, 401
        session.clear()
        return {}, 204

class Notes(Resource):
    def get(self):
        uid = current_user_id()
        if not uid:
            return {"error": "Unauthorized"}, 401

        page = max(request.args.get("page", 1, type=int), 1)
        per_page = max(request.args.get("per_page", 5, type=int), 1)

        pag = Note.query.filter_by(user_id=uid).paginate(
            page=page, per_page=per_page, error_out=False
        )
        items = [note_schema.dump(n) for n in pag.items]

        return {
            "page": page,
            "per_page": per_page,
            "total": pag.total,
            "total_pages": pag.pages,
            "items": items,
        }, 200

    def post(self):
        uid = current_user_id()
        if not uid:
            return {"error": "Unauthorized"}, 401

        data = request.get_json() or {}
        try:
            note = Note(title=data.get("title"), content=data.get("content"), user_id=uid)
            db.session.add(note)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return {"errors": [str(e)]}, 422

        return note_schema.dump(note), 201

class NoteDetail(Resource):
    def patch(self, note_id):
        uid = current_user_id()
        if not uid:
            return {"error": "Unauthorized"}, 401

        note = Note.query.filter_by(id=note_id, user_id=uid).first()
        if not note:
            return {"error": "Not found"}, 404

        data = request.get_json() or {}
        if "title" in data:
            note.title = data["title"]
        if "content" in data:
            note.content = data["content"]

        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            return {"errors": [str(e)]}, 422

        return note_schema.dump(note), 200

    def delete(self, note_id):
        uid = current_user_id()
        if not uid:
            return {"error": "Unauthorized"}, 401

        note = Note.query.filter_by(id=note_id, user_id=uid).first()
        if not note:
            return {"error": "Not found"}, 404

        db.session.delete(note)
        db.session.commit()
        return {}, 204

api.add_resource(Signup, "/signup")
api.add_resource(CheckSession, "/check_session")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(Notes, "/notes")
api.add_resource(NoteDetail, "/notes/<int:note_id>")

if __name__ == "__main__":
    app.run(port=5555, debug=True)
