"""Flask-Login's user object: a thin wrapper around a `user` table row."""


class User:
    def __init__(self, row):
        self.id = row["id"]
        self.email = row["email"]
        self.name = row["name"]
        self.password_hash = row["password_hash"]
        self.google_sub = row["google_sub"]

    def get_id(self):
        return str(self.id)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False
