
import os


class Settings:
    def __init__(self):
        # Mandatory secret for webhook signature verification
        self.WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

        # Database URL (SQLite)
        self.DATABASE_URL = os.getenv(
            "DATABASE_URL", "sqlite:////data/app.db"
        )

        # Logging level
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

        # Validate mandatory configs
        if not self.WEBHOOK_SECRET:
            self.ready = False
        else:
            self.ready = True


# Create a single settings object to be reused everywhere
settings = Settings()
