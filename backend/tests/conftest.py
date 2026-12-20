import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["ADMIN_EMAILS"] = "admin@x.com"
os.environ.pop("ANTHROPIC_API_KEY", None)
if os.path.exists("test.db"):
    os.remove("test.db")
