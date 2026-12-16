import json

from shuffle_sdk import AppBase

from linkcore import LinkError, build


class BrowserBoxLink(AppBase):
    __version__ = "1.0.0"
    app_name = "browserbox-link"

    def __init__(self, redis, logger, console_logger=None):
        super().__init__(redis, logger, console_logger)

    def open_in_browserbox(self, login_link, suspicious_url):
        """Return the login link with suspicious_url added; fetch nothing, log nothing."""
        try:
            link = build(str(login_link), str(suspicious_url))
        except LinkError as err:
            return json.dumps({"success": False, "reason": str(err)})
        return json.dumps({"success": True, "link": link})


if __name__ == "__main__":
    BrowserBoxLink.run()
