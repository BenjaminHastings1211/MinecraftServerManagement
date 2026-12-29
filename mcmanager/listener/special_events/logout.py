import re

from mcmanager.listener.base import Event
from mcmanager.database import sessions, players


class Logout(Event):
    pattern = re.compile(
        r"^(?:System chat: )?(?P<player>\w+)(?: left the game| lost connection: .*)$"
    )

    @property
    def player(self):
        return self.match["player"]

    def action(self, db):
        player_info = players.get(db, self.server.id, self.player)

        # Never recorded, e.g. disconnected before joining.
        if player_info is None:
            return

        # remove stats from cache
        self.server.statsService.unload(player_info["uuid"])

        sessions.end(db, self.server.id, self.player, at = self.when)
