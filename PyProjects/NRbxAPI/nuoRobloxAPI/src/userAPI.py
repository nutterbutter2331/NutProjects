import requests
import json
import os

from urllib.parse import quote
from typing import Any, Iterable, Literal, TYPE_CHECKING
from .essential import roblox_website, Snowflake

from datetime import datetime

if TYPE_CHECKING:
    from .robloxAPI import RobloxAPI

class UserAPI(Snowflake):
    FRIENDS = roblox_website("friends")
    PRESENCE = roblox_website("presence")
    USERS = roblox_website("users")


    def __init__(self, userId: int | str, RBXAPI:"RobloxAPI"):
        """
        Returns a new UserAPI with the given UserId and RobloxAPI

        Args:
            userId (int | str):
                The userId.
            RBXAPI (RobloxAPI):
                The parent RobloxAPI
        """
        super().__init__(userId)
        self.rbx = RBXAPI

    def get_user(self, userId:int|str=None):
        userId = userId or self.id
        response = self.rbx._request(
            "GET",
            f"/cloud/v2/users/{quote(str(userId))}",
            )
        return response

    def val_displayName(self, displayName:str, birthdate:datetime|str):
        response = self.rbx._request(
            "GET",
            "/v1/display-names/validate",
            base_url=self.USERS,
            params={
                "displayName":displayName,
                "birthdate":birthdate.isoformat() if isinstance(birthdate, datetime) else birthdate
            }
        )
        return response
        
    
    
