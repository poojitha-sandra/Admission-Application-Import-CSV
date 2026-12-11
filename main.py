import os
from importer import import_file, InvalidFileError, LAST_FEE_DATE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = "admission.csv"

result = {"file": None, "imported": [], "skipped": []}


def import_applications():
    print("\nIMPORT APPLICATIONS FROM CSV")

    try:
        file_name = input("Enter CSV file name (Enter = admission.csv): ").strip()
        if not file_name:
            file_name = DEFAULT_FILE

        path = os.path.join(BASE_DIR, file_name)
        imported, skipped = import_file(path)

    except (EOFError, KeyboardInterrupt):
        print("\nImport cancelled.")
        return

    except FileNotFoundError:
        print("Error: File not found:", file_name)
        return

    except InvalidFileError as error:
        print("Error: Cannot import this file -", error)
        return

    except (OSError, UnicodeError) as error:
        print("Error reading file:", error)
        return

    result["file"] = file_name
    result["imported"] = imported
    result["skipped"] = skipped

    for line_no, reason in skipped:
        print("Line", line_no, "skipped:", reason)

    print("Import finished. Imported:", len(imported), "| Skipped:", len(skipped))


def view_imported():
    print("\nIMPORTED APPLICATIONS (merit order by rank)")

    if not result["imported"]:
        print("No applications imported yet.")
        return

    print("-" * 66)
    print(f"{'Rank':>6}  {'App ID':<8}{'Name':<16}{'Marks':>6}  {'Cat':<5}{'Branch':<7}{'Fee Date'}")
    print("-" * 66)

    for app in sorted(result["imported"], key=lambda a: a["rank"]):
        print(f"{app['rank']:>6}  {app['app_id']:<8}{app['name']:<16}"
              f"{app['marks']:>6.1f}  {app['category']:<5}{app['branch']:<7}{app['fee_date']}")

    print("-" * 66)


def view_skipped():
    print("\nSKIPPED LINES WITH REASON")

    if result["file"] is None:
        print("No file imported yet.")
        return

    if not result["skipped"]:
        print("No lines were skipped.")
        return

    for line_no, reason in result["skipped"]:
        print("Line", line_no, ":", reason)


def show_summary():
    print("\nIMPORT SUMMARY")

    if result["file"] is None:
        print("No file imported yet.")
        return

    imported = len(result["imported"])
    skipped = len(result["skipped"])
    total = imported + skipped

    print("File            :", result["file"])
    print("Lines checked   :", total)
    print("Imported        :", imported)
    print("Skipped         :", skipped)

    if total > 0:
        print("Import rate     :", round(imported / total * 100, 1), "%")

    print("Fee last date   :", LAST_FEE_DATE)

    branch_count = {}
    for app in result["imported"]:
        branch_count[app["branch"]] = branch_count.get(app["branch"], 0) + 1

    for branch, count in sorted(branch_count.items()):
        print("  " + branch.ljust(6), ":", count)


def main():
    while True:
        print("\n==========================================")
        print("      ADMISSION APPLICATION IMPORT")
        print("              FROM CSV FILE")
        print("==========================================")

        print("\nMAIN MENU")
        print("1. Import Applications from CSV")
        print("2. View Imported Applications")
        print("3. View Skipped Lines with Reason")
        print("4. Show Import Summary")
        print("5. Exit")

        try:
            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                import_applications()

            elif choice == "2":
                view_imported()

            elif choice == "3":
                view_skipped()

            elif choice == "4":
                show_summary()

            elif choice == "5":
                print("\nThank you for using the Admission Import tool!")
                break

            else:
                print("Invalid choice! Enter a number between 1 and 5.")

        except (EOFError, KeyboardInterrupt):
            print("\nProgram closed safely.")
            break

        except Exception as error:
            print("Unexpected error:", error)


if __name__ == "__main__":
    main()