import csv
from datetime import date, datetime

COLUMNS = ["app_id", "name", "marks", "rank", "category", "branch", "fee_date"]
CATEGORIES = ("OC", "BC", "SC", "ST", "EWS")
BRANCHES = ("CSE", "AIML", "ECE", "EEE", "MECH", "CIVIL")
LAST_FEE_DATE = date(2026, 7, 31)


class InvalidLineError(Exception):
    """Raised when one line of the CSV file breaks a rule."""


class InvalidFileError(Exception):
    """Raised when the whole file cannot be used (empty or wrong header)."""


def check_line(row, seen_ids):
    if len(row) != len(COLUMNS):
        raise InvalidLineError("expected 7 values, found " + str(len(row)))

    app_id, name, marks, rank, category, branch, fee_date = [v.strip() for v in row]

    if not app_id:
        raise InvalidLineError("application ID is empty")

    if app_id.upper() in seen_ids:
        raise InvalidLineError("duplicate application ID " + app_id)

    if not name:
        raise InvalidLineError("applicant name is empty")

    try:
        marks = float(marks)
    except ValueError:
        raise InvalidLineError("marks '" + marks + "' is not a number") from None

    if not 0 <= marks <= 100:
        raise InvalidLineError("marks must be between 0 and 100")

    try:
        rank = int(rank)
    except ValueError:
        raise InvalidLineError("rank '" + rank + "' is not a whole number") from None

    if rank <= 0:
        raise InvalidLineError("rank must be greater than 0")

    category = category.upper()
    if category not in CATEGORIES:
        raise InvalidLineError("unknown category '" + category + "'")

    branch = branch.upper()
    if branch not in BRANCHES:
        raise InvalidLineError("unknown branch '" + branch + "'")

    try:
        paid_on = datetime.strptime(fee_date, "%Y-%m-%d").date()
    except ValueError:
        raise InvalidLineError("fee date '" + fee_date + "' is not a valid date") from None

    if paid_on > LAST_FEE_DATE:
        raise InvalidLineError("fee paid after the last date " + str(LAST_FEE_DATE))

    return {
        "app_id": app_id,
        "name": name,
        "marks": marks,
        "rank": rank,
        "category": category,
        "branch": branch,
        "fee_date": paid_on,
    }


def import_file(path):
    imported = []
    skipped = []
    seen_ids = set()

    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)

        header = next(reader, None)
        if header is None:
            raise InvalidFileError("the file is empty")

        if [h.strip().lower() for h in header] != COLUMNS:
            raise InvalidFileError("first line must be: " + ",".join(COLUMNS))

        while True:
            try:
                row = next(reader)
            except StopIteration:
                break
            except csv.Error as error:
                skipped.append((reader.line_num, "CSV format error: " + str(error)))
                continue

            line_no = reader.line_num

            if not any(value.strip() for value in row):
                skipped.append((line_no, "blank line"))
                continue

            try:
                application = check_line(row, seen_ids)
            except InvalidLineError as error:
                skipped.append((line_no, str(error)))
            except Exception as error:
                skipped.append((line_no, "unexpected error: " + str(error)))
            else:
                imported.append(application)
                seen_ids.add(application["app_id"].upper())

    return imported, skipped