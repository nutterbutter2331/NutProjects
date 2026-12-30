from urllib.parse import quote
from typing import Any, TYPE_CHECKING
from .essential import Snowflake, roblox_website

if TYPE_CHECKING:
    from .robloxAPI import RobloxAPI

class UniverseAPI(Snowflake):
    GAMES = roblox_website("games")

    def __init__(self, universeId: str | int, RBXAPI: "RobloxAPI", *, RES_SERVERS_ON_EXIT: bool = False):
        """
        Initializes a new UniverseAPI with universeId and RBXAPI

        If you already have a RobloxAPI instance and want to have RBXAPI as the instance,
        use RobloxAPI.GetUniverseAPI() instead.

        Args:
            universeId (str | int):
                The universe id
            RBXAPI (RobloxAPI):
                The parent Roblox API
            RES_SERVERS_ON_EXIT (bool):
                Whether to restart servers on exiting a with statement. (Defaults to False.)
        """
        super().__init__(universeId)
        self.rbx = RBXAPI
        self.RES_SERVERS_ON_EXIT = RES_SERVERS_ON_EXIT

    def __enter__(self):
        return self

    def __exit__(self):
        if self.RES_SERVERS_ON_EXIT:
            self.restart_servers()

    def _path(self, endpoint=""):
        base = f"/cloud/v2/universes/{quote(self.strId, safe='')}"

        return (f"{base}/{endpoint}" if not endpoint.startswith(":") else f"{base}{endpoint}") if endpoint else base

    # UNIVERSE INFORMATION

    def get_info(self):
        """Gets the Universe's information"""
        return self.rbx._request(
            "GET", self._path()
        )

    def update_info(self, data: dict):
        """Updates the Universe's information"""
        return self.rbx._request(
            "PATCH", self._path(), json=data
        )

    # DATASTORES

    def list_datastores(
        self,
        getDataStoresOnly=False,
        maxPageSize=100
    ):
        """Lists the datastores inside the Universe"""
        result = self.rbx._paginate(
            self._path("data-stores"),
            params={"maxPageSize": maxPageSize},
            result_key="dataStores"
        )

        return result if not getDataStoresOnly else [
            item for item in result
        ]

    def delete_datastore(self, datastoreId: str):
        """Deletes a datastore."""
        return self.rbx._request(
            "DELETE",
            self._path(
                f"data-stores/{quote(datastoreId, safe='')}"
            )
        )

    # DATASTORE ENTRIES

    def ds_list_entries(
        self,
        datastoreId: str,
        scope="global",
        prefix=None,
        maxPageSize=100
    ):
        """Lists the entries inside DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}/entries"
        )

        params = {
            "scope": scope,
            "maxPageSize": maxPageSize
        }

        if prefix is not None:
            params["prefix"] = prefix

        return self.rbx._paginate(
            path,
            params=params,
            result_key="dataStoreEntries"
        )

    def ds_get_entry(
        self,
        datastoreId: str,
        entryId: str,
        scope="global"
    ):
        """Gets an entry 'entryId' from DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}"
            f"/entries/{quote(entryId, safe='')}"
        )

        return self.rbx._request(
            "GET", path,
            params={"scope": scope}
        )

    def ds_create_entry(
        self,
        datastoreId: str,
        entryId: str,
        value: Any,
        scope="global"
    ):
        """Creates an entry 'entryId' in DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}/entries"
        )

        return self.rbx._request(
            "POST",
            path,
            params={
                "id": entryId,
                "scope": scope
            },
            json={"value": value}
        )

    def ds_update_entry(
        self,
        datastoreId: str,
        entryId: str,
        value: Any,
        scope="global"
    ):
        """Updates an entry 'entryId' in DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}"
            f"/entries/{quote(entryId, safe='')}"
        )

        return self.rbx._request(
            "PATCH",
            path,
            params={"scope": scope},
            json={"value": value}
        )

    def ds_delete_entry(
        self,
        datastoreId: str,
        entryId: str,
        scope="global"
    ):
        """Deletes the entry 'entryId' in DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}"
            f"/entries/{quote(entryId, safe='')}"
        )

        return self.rbx._request(
            "DELETE",
            path,
            params={"scope": scope}
        )

    def ds_increment_entry(
        self,
        datastoreId: str,
        entryId: str,
        amount: int | float,
        scope="global"
    ):
        """Increments entry 'entryId' by 'amount' in DataStore 'datastoreId'"""
        path = self._path(
            f"data-stores/{quote(datastoreId, safe='')}"
            f"/entries/{quote(entryId, safe='')}:increment"
        )

        return self.rbx._request(
            "POST",
            path,
            params={"scope": scope},
            json={"amount": amount}
        )

    # CROSS-SERVER MESSAGING

    def publish_message(self, topic: str, message: str):
        """Publishes a Message like MessagingService through a topic across servers."""
        path = self._path(":publishMessage")

        return self.rbx._request(
            "POST",
            path,
            json={
                "topic": topic,
                "message": message
            }
        )

    # GAMEPASSES

    def create_gamepass(
        self,
        name: str,
        description=None,
        isForSale: bool = False,
        price: int = 5
    ):
        if not name:
            raise ValueError("Creating a gamepass requires a name!")

        path = (
            f"/game-passes/v1/universes/"
            f"{quote(self.strId, safe='')}/game-passes"
        )
        data = {
            "name": name,
            "description": description,
            "isForSale": isForSale,
            "price": price
        }
        files = {
            key: (None, str(value))
            for key, value in data.items()
        }

        return self.rbx._request(
            "POST",
            path,
            files=files
        )

    def restart_servers(self, 
                place_ids: list[int] | None = None,
                close_all_versions: bool = False,
                bleed_off_servers: bool = False,
                bleed_off_duration_minutes: int = 10
        ):
        """Restarts active servers for a specific universe. 
        Defaults to only restarting servers running older versions, 
        but can be configured to restart all servers regardless of version. 
        Used for releasing experience updates.
        """
        path = self._path(":restartServers")
        data = {
            "closeAllVersions": close_all_versions,
            "bleedOffServers": bleed_off_servers,
            "bleedOffDurationMinutes": bleed_off_duration_minutes
        }
        if place_ids is not None:
            data["placeIds"] = place_ids

        return self.rbx._request(
            "POST",
            path,
            json=data,
            headers={
                "Content-Type":"application/json"
            }
        )
    def is_private_servers_enabled(self):
        """Checks if private servers are enabled in the universe."""
        response = self.rbx._request(
            "GET",
            f"/v1/private-servers/enabled-in-universe/{quote(self.strId)}",
            base_url=self.GAMES
        )
        return response["privateServersEnabled"]