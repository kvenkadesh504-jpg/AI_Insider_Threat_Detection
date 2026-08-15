"""
Seed the database with a default admin account and a sample employee.
Run with:  python -m database.seed
"""
from app import create_app
from database.db import db, bcrypt
from database.models import User


def seed():
    app = create_app()
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(username="admin").first():
            admin = User(
                full_name="System Administrator",
                email="admin@company.com",
                username="admin",
                password_hash=bcrypt.generate_password_hash("Admin@123").decode("utf-8"),
                role="admin",
                department="IT Security",
            )
            db.session.add(admin)
            print("Created default admin -> username: admin / password: Admin@123")

        if not User.query.filter_by(username="jdoe").first():
            emp = User(
                full_name="John Doe",
                email="jdoe@company.com",
                username="jdoe",
                password_hash=bcrypt.generate_password_hash("Employee@123").decode("utf-8"),
                role="employee",
                department="Finance",
            )
            db.session.add(emp)
            print("Created sample employee -> username: jdoe / password: Employee@123")

        db.session.commit()
        print("Seeding complete.")


if __name__ == "__main__":
    seed()
