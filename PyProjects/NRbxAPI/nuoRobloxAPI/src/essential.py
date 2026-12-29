def roblox_website(kw:str|None = None):
    return f"https://{kw}.roblox.com" if kw is not None else f"https://www.roblox.com"

class Snowflake:
    """A Snowflake is a class that has an id Usually referring to Universes, Users, etc."""
    def __init__(self, identity):
        self.id = int(identity)
        self.strId = str(identity)