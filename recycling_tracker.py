from decimal import Decimal, InvalidOperation


def positive_number(value):
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("Enter a number, such as 12.5.")
    if not number.is_finite() or number <= 0:
        raise ValueError("The number must be greater than zero.")
    return number


def check_week(week):
    if type(week) is not int or week < 1 or week > 52:
        raise ValueError("The week must be a whole number from 1 to 52.")


class CollectionRecord:
    def __init__(self, collection_id, group, material, weight, week):
        if not collection_id.strip() or not group.strip() or not material.strip():
            raise ValueError("ID, group and material cannot be empty.")
        check_week(week)
        self.collection_id = collection_id.strip()
        self.group = group.strip().lower()
        self.material = material.strip().lower()
        self.weight = positive_number(weight)
        self.week = week


class RecyclingTracker:
    def __init__(self):
        self.records = []
        self.targets = {}

    def set_target(self, group, target):
        group = group.strip().lower()
        if not group:
            raise ValueError("Enter a group name.")
        self.targets[group] = positive_number(target)

    def add_record(self, record):
        if record.group not in self.targets:
            raise ValueError("Set this group's target first.")
        for existing in self.records:
            if existing.collection_id == record.collection_id:
                raise ValueError("That collection ID already exists.")
        self.records.append(record)

    def edit_record(self, old_id, new_record):
        if new_record.group not in self.targets:
            raise ValueError("Set the new group's target first.")
        for record in self.records:
            if record.collection_id == new_record.collection_id:
                if record.collection_id != old_id:
                    raise ValueError("That collection ID already exists.")
        for index, record in enumerate(self.records):
            if record.collection_id == old_id:
                self.records[index] = new_record
                return
        raise ValueError("Collection ID not found.")

    def delete_record(self, collection_id):
        for record in self.records:
            if record.collection_id == collection_id:
                self.records.remove(record)
                return
        raise ValueError("Collection ID not found.")

    def search_records(self, text):
        matches = []
        text = text.strip().lower()
        for record in self.records:
            if (text in record.collection_id.lower()
                    or text in record.group or text in record.material):
                matches.append(record)
        return matches

    def totals(self, start_week, end_week):
        check_week(start_week)
        check_week(end_week)
        if start_week > end_week:
            raise ValueError("Start week cannot be after end week.")
        group_totals = {}
        material_totals = {}
        for group in self.targets:
            group_totals[group] = Decimal("0")
        for record in self.records:
            if start_week <= record.week <= end_week:
                group_totals[record.group] += record.weight
                if record.material not in material_totals:
                    material_totals[record.material] = Decimal("0")
                material_totals[record.material] += record.weight
        return group_totals, material_totals

    def progress(self, group, total):
        target = self.targets[group]
        percentage = total / target * 100
        remaining = max(target - total, 0)
        return percentage, remaining

    def show_report(self, start_week, end_week):
        groups, materials = self.totals(start_week, end_week)
        print("\nGROUP TOTALS (highest first)")
        ordered_groups = sorted(groups, key=groups.get, reverse=True)
        for group in ordered_groups:
            print(f"{group}: {groups[group]:.2f} kg")
        if groups:
            highest = max(groups.values())
            print("ALL HIGHEST GROUPS:")
            for group in groups:
                if groups[group] == highest:
                    print(f"{group}: {highest:.2f} kg")
        else:
            print("No groups yet.")

        print("\nMATERIAL TOTALS")
        for material in materials:
            print(f"{material}: {materials[material]:.2f} kg")

        print("\nTARGET PROGRESS")
        for group in groups:
            percentage, remaining = self.progress(group, groups[group])
            print(f"{group}: {percentage:.2f}% | {remaining:.2f} kg still needed")

    def compare_weeks(self, first_week, second_week):
        first, unused = self.totals(first_week, first_week)
        second, unused = self.totals(second_week, second_week)
        changes = {}
        for group in self.targets:
            changes[group] = second[group] - first[group]
        overall = sum(second.values()) - sum(first.values())
        return first, second, changes, overall

    def show_comparison(self, first_week, second_week):
        first, second, changes, overall = self.compare_weeks(first_week, second_week)
        print(f"\nWeek {first_week} compared with week {second_week}")
        for group in self.targets:
            if changes[group] > 0:
                direction = "increase"
            elif changes[group] < 0:
                direction = "decrease"
            else:
                direction = "no change"
            print(f"{group}: {first[group]:.2f} -> {second[group]:.2f} kg")
            print(f"  Change: {changes[group]:+.2f} kg ({direction})")
        print(f"Overall change: {overall:+.2f} kg")


def read_record():
    return CollectionRecord(
        input("Collection ID: "),
        input("Group: "),
        input("Material: "),
        input("Weight in kg: "),
        int(input("Week (1-52): ")),
    )


def main():
    tracker = RecyclingTracker()
    print("Data is kept only until you close the program.")
    while True:
        print("\n1. Set a group's target")
        print("2. Add a collection")
        print("3. Edit a collection")
        print("4. Delete a collection")
        print("5. Search collections (Enter lists all)")
        print("6. Show totals, leaders and target progress")
        print("7. Compare two weeks")
        print("0. Exit")
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                tracker.set_target(input("Group: "), input("Target in kg: "))
                print("Target stored.")
            elif choice == "2":
                tracker.add_record(read_record())
                print("Collection added.")
            elif choice == "3":
                old_id = input("ID to edit: ").strip()
                print("Enter all the replacement details:")
                tracker.edit_record(old_id, read_record())
                print("Collection updated.")
            elif choice == "4":
                tracker.delete_record(input("ID to delete: ").strip())
                print("Collection deleted.")
            elif choice == "5":
                matches = tracker.search_records(input("Search ID, group or material: "))
                for record in matches:
                    print(f"{record.collection_id} | {record.group} | {record.material}"
                          f" | {record.weight} kg | week {record.week}")
                if not matches:
                    print("No matching records.")
            elif choice == "6":
                start = int(input("Start week: "))
                end = int(input("End week: "))
                tracker.show_report(start, end)
            elif choice == "7":
                first = int(input("First week: "))
                second = int(input("Second week: "))
                tracker.show_comparison(first, second)
            elif choice == "0":
                break
            else:
                print("Choose a number from the menu.")
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
