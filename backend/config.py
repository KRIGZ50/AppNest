import dotenv
import os


dotenv.load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath("appnest.db"))
DATABASE_PATH = os.path.join(BASE_DIR , "appnest.db")

RESEND_API_KEY = os.environ.get("RESEND_API_KEY")