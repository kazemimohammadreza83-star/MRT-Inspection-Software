
from datetime import date, datetime

from persiantools.jdatetime import JalaliDate


def to_jalali(value):
    """
    Convert a Gregorian date or datetime to a Jalali date string.
    """

    if isinstance(value, datetime):
        value = value.date()

    if isinstance(value, date):
        jalali_date = JalaliDate(value)
        return jalali_date.strftime("%Y/%m/%d")

    if isinstance(value, str):
        try:
            gregorian_date = date.fromisoformat(value)
            jalali_date = JalaliDate(gregorian_date)
            return jalali_date.strftime("%Y/%m/%d")
        except ValueError:
            return value

    return "—"


def jalali_month_info(year, month):
    """
    Return the number of days and the starting weekday of a Jalali month.
    Weekdays are numbered from Saturday (0) to Friday (6).
    """

    if type(year) is not int or type(month) is not int:
        raise ValueError("Year and month must be integers.")

    if year < 1 or not 1 <= month <= 12:
        raise ValueError("Invalid Jalali year or month.")

    first_day = JalaliDate(year, month, 1)
    first_gregorian_day = first_day.to_gregorian()

    starting_weekday = (first_gregorian_day.weekday() + 2) % 7

    if month <= 6:
        days_in_month = 31

    elif month <= 11:
        days_in_month = 30

    else:
        next_year_start = JalaliDate(
            year + 1, 1, 1
        ).to_gregorian()

        current_year_start = JalaliDate(
            year, 1, 1
        ).to_gregorian()

        days_in_year = (
            next_year_start - current_year_start
        ).days

        days_in_month = 30 if days_in_year == 366 else 29

    return days_in_month, starting_weekday


def jalali_to_gregorian(year, month, day):
    """
    Convert a Jalali date to a Gregorian date.
    """

    try:
        jalali_date = JalaliDate(year, month, day)
        return jalali_date.to_gregorian()

    except ValueError as error:
        raise ValueError("Invalid Jalali date.") from error
