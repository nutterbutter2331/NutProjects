import requests
import os

from urllib.parse import quote
from typing import Iterable, Literal, Callable, Any
from dotenv import load_dotenv

from .universeAPI import UniverseAPI
from .userAPI import UserAPI
from .essential import roblox_website

class RobloxAPI:
    """Synchronous Roblox API"""

    BASE_URL = roblox_website("apis")
    class utils:
        @staticmethod
        def get(iterable: Iterable[dict], **kwargs):
            for v in iterable:
                if all(v.get(key) == value for key, value in kwargs.items()):
                    return v
    def __init__(self, api_key: str | None = None, ROBLOSECURITY: str | None = None, *, LOAD_DOTENV=False):
        """
        Returns a new RobloxAPI with x-api-key as api_key
        
        Args:
            api_key (str | None): Your roblox API key. 
                (If not given, tries to load from environment variable "ROBLOX_API_KEY")
            ROBLOSECURITY (str | None): Your `.ROBLOSECURITY`.
                (If not given, tries to load from environment variable "ROBLOSECURITY")
            LOAD_DOTENV (bool): 
                (Keyword-Only) Whether to load your .env file or not.
        """
        if LOAD_DOTENV:
            load_dotenv(verbose=True)
        self.apikey = api_key or os.getenv("ROBLOX_API_KEY")
        self.robloxsecurity = ROBLOSECURITY or os.getenv("ROBLOSECURITY")

        if not (self.apikey or self.robloxsecurity):
            raise ValueError(
                "Roblox API operations require an Authentication!\n"
                "Provide one through api_key or set "
                "ROBLOX_API_KEY in your environment."
            )

        self.session = requests.Session()
        if self.apikey:
            self.session.headers.update({
                "x-api-key": self.apikey
            })
        if self.robloxsecurity:
            self.session.cookies.set(
                ".ROBLOSECURITY",
                self.robloxsecurity,
                domain=".roblox.com"
            )


    # SHARED HTTP HANDLER

    def _request(
        self,
        method: str,
        endpoint: str,
        *,
        params=None,
        json=None,
        data=None,
        headers=None,
        base_url=None,
        keyword=None,
        files=None,
        NotOKHandler:Callable=None,
        timeout=15
    ):
        response = self.session.request(
            method,
            ((base_url or self.BASE_URL) if not keyword else roblox_website(keyword)) + endpoint,
            params=params,
            json=json,
            data=data,
            headers=headers,
            timeout=timeout,
            files=files
        )
        if not response.ok:
            if NotOKHandler:
                returned = None
                try:
                    r:dict|Any = response.json()
                    returned = NotOKHandler(response.status_code, r)
                except requests.exceptions.JSONDecodeError:
                    returned = NotOKHandler(response.status_code, response.text)
                return returned
            print(response.status_code)
            message = None
            try:
                r = response.json()
                message:str|None = r.get("message", None)
                if not message:
                    message = r.get("error", None)
            except requests.exceptions.JSONDecodeError:
                message = response.text
            print(response.headers)
            print(message)
            return None
        
        if not response.content:
            return None

        try:
            return response.json()
        except requests.exceptions.JSONDecodeError:
            return response.text

    # PAGINATION

    def _paginate(
        self,
        endpoint: str,
        params=None,
        result_key="data",
        maxPages=None
    ):
        results = []
        params = dict(params or {})
        pageToken = None
        pages = 0

        while True:
            if pageToken:
                params["pageToken"] = pageToken
            else:
                params.pop("pageToken", None)

            response = self._request(
                "GET",
                endpoint,
                params=params
            )

            results.extend(response.get(result_key, []))

            pageToken = response.get("nextPageToken")
            pages += 1

            if not pageToken:
                break

            if maxPages is not None and pages >= maxPages:
                break

        return results

    # CREATOR STORE

    def search_creator_store(
        self,
        query,
        category:Literal["Model", "Audio", "Decal", "Plugin", "MeshPart", "Video", "FontFamily"] = "Model"
    ):
        """
        Searches the Creator Store with the given category and query
        
        Args:
            query (str):
                The search query.
            category (RBXCreatorCategoryType):
                The category to search. (Defaults to "Model")
        """
        return self._request(
            "GET",
            "/toolbox-service/v2/assets:search",
            params={
                "searchCategoryType": category,
                "query": query
            }
        )

    def get_asset_details(self, assetId: int | str):
        """Gets the details of the asset 'assetId'"""
        return self._request(
            "GET",
            f"/toolbox-service/v2/assets/{quote(str(assetId), safe='')}"
        )

    # UNIVERSE MANAGEMENT

    def universe(self, universeID: str | int, **kwargs):
        """
        Returns a UniverseAPI with RBXAPI as this current RobloxAPI and universeID as the Universe id

        Args:
            universeID (str | int):
                The universe id.
            **kwargs:
                Optional keyword arguments that `UniverseAPI()` accept.
        """
        return UniverseAPI(universeID, RBXAPI=self, **kwargs)

    def user(self, userId:int|str):
        """
        Returns a UserAPI with RBXAPI as this current RobloxAPI and userId as the User Id

        Args:
            userId (int | str):
                The user's id.
        """
        return UserAPI(userId, RBXAPI=self)

    def close(self):
        """Closes the current session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()