import os

from nuoRobloxAPI.src.nuoRobloxAPI import RobloxAPI
from pprint import pprint
from dotenv import load_dotenv

# load_dotenv()

NUT_USER_ID = 4968091682

with RobloxAPI(os.getenv("ROBLOX_API_KEY")) as rbx:
    user = rbx.user(NUT_USER_ID)
    pprint(user.get_user())