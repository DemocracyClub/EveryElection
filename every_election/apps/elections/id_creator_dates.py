"""Default date shown by the election ID creator."""

import datetime


def default_poll_date_parts(today=None):
    """Day, month and year for a poll about 45 days ahead.

    The day stays blank. Month and year both come from that future
    date. Using today's year shows January of this year once the
    suggestion has crossed into January.
    """
    if today is None:
        today = datetime.date.today()
    suggested = today + datetime.timedelta(days=45)
    return ["", suggested.month, suggested.year]
