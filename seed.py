import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from database import Database
from models.user import User
Database().setup()
try:
    u = User.register("demo", "demo123")
    print(f"✅ Demo user created: {u}")
except ValueError:
    print("ℹ️  Demo user already exists — good to go!")
