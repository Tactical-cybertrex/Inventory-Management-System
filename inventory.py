from colorama import Fore, Style, init
from tabulate import tabulate

# Initialize Colorama
init(autoreset=True)

# ===============================
# BITWISE STATUS FLAGS
# ===============================

STATUS_IN_STOCK = 1       # 0001
STATUS_LOW_STOCK = 2      # 0010
STATUS_DISCONTINUED = 4   # 0100
STATUS_ON_SALE = 8        # 1000

# ===============================
# USER PERMISSIONS
# ===============================

PERM_VIEW = 1
PERM_ADD = 2
PERM_EDIT = 4
PERM_DELETE = 8


# ===============================
# INVENTORY ITEM CLASS
# ===============================

class InventoryItem:

    def __init__(self, item_id, name, category, price, quantity):

        self.item_id = item_id
        self.name = name
        self.category = category
        self.price = price
        self.quantity = quantity

        self.status_flags = 0

        self.update_status()

    # --------------------------

    def update_status(self):

        self.status_flags = 0

        if self.quantity > 0:
            self.status_flags |= STATUS_IN_STOCK

        if 0 < self.quantity < 5:
            self.status_flags |= STATUS_LOW_STOCK

        if self.quantity >= 50:
            self.status_flags |= STATUS_ON_SALE

    # --------------------------

    def get_status(self):

        status = []

        if self.status_flags & STATUS_IN_STOCK:
            status.append("In Stock")

        if self.status_flags & STATUS_LOW_STOCK:
            status.append(Fore.YELLOW + "Low Stock" + Style.RESET_ALL)

        if self.status_flags & STATUS_ON_SALE:
            status.append(Fore.GREEN + "On Sale" + Style.RESET_ALL)

        if self.quantity == 0:
            status.append(Fore.RED + "Out of Stock" + Style.RESET_ALL)

        return ", ".join(status)

    # --------------------------

    def inventory_value(self):

        return self.price * self.quantity


# ===============================
# INVENTORY SYSTEM
# ===============================

class InventorySystem:

    def __init__(self):

        self.inventory = []

        self.next_id = 1

        # Administrator permissions
        self.user_permissions = (
            PERM_VIEW |
            PERM_ADD |
            PERM_EDIT |
            PERM_DELETE
        )

        self.load_sample_data()

    # --------------------------

    def load_sample_data(self):

        sample_items = [

            ("Milk", "Food", 3.50, 45),

            ("Bread", "Food", 2.20, 15),

            ("Laptop", "Electronics", 850.00, 3),

            ("Phone Charger", "Accessories", 18.99, 60),

            ("Rice", "Groceries", 12.50, 80)

        ]

        for name, category, price, quantity in sample_items:

            item = InventoryItem(

                self.next_id,
                name,
                category,
                price,
                quantity

            )

            self.inventory.append(item)

            self.next_id += 1

    # --------------------------

    def check_permission(self, permission):

        if self.user_permissions & permission:

            return True

        print(Fore.RED +
              "Permission Denied." +
              Style.RESET_ALL)

        return False

        # ===============================
    # ADD NEW INVENTORY ITEM
    # ===============================

    def add_item(self):

        if not self.check_permission(PERM_ADD):
            return

        print(Fore.CYAN +
              "\n--- Add New Inventory Item ---" +
              Style.RESET_ALL)

        try:

            name = input("Enter item name: ").strip().title()

            if name == "":
                raise ValueError("Item name cannot be empty.")

            category = input("Enter category: ").strip().title()

            # Price validation
            while True:

                try:

                    price = float(
                        input("Enter price: ")
                    )

                    if price < 0:
                        raise ValueError

                    break

                except ValueError:

                    print(
                        Fore.RED +
                        "Please enter a valid positive price." +
                        Style.RESET_ALL
                    )

            # Quantity validation
            while True:

                try:

                    quantity = int(
                        input("Enter quantity: ")
                    )

                    if quantity < 0:
                        raise ValueError

                    break

                except ValueError:

                    print(
                        Fore.RED +
                        "Please enter a valid whole number." +
                        Style.RESET_ALL
                    )

            # Nested decision making
            if quantity == 0:

                print(
                    Fore.RED +
                    "Warning: Item is out of stock." +
                    Style.RESET_ALL
                )

            elif quantity < 5:

                if price > 100:

                    print(
                        Fore.YELLOW +
                        "High-value item with low stock." +
                        Style.RESET_ALL
                    )

                else:

                    print(
                        Fore.YELLOW +
                        "Low stock warning." +
                        Style.RESET_ALL
                    )

            elif quantity >= 50:

                print(
                    Fore.GREEN +
                    "Bulk stock detected. Item marked as On Sale." +
                    Style.RESET_ALL
                )

            else:

                print(
                    "Normal stock level."
                )

            item = InventoryItem(

                self.next_id,
                name,
                category,
                price,
                quantity

            )

            self.inventory.append(item)

            self.next_id += 1

            print(
                Fore.GREEN +
                f"{name} added successfully!" +
                Style.RESET_ALL
            )

        except Exception as error:

            print(
                Fore.RED +
                f"Error: {error}" +
                Style.RESET_ALL
            )

    # ===============================
    # DISPLAY INVENTORY
    # ===============================

    def view_inventory(self):

        if not self.check_permission(PERM_VIEW):
            return

        if len(self.inventory) == 0:

            print(
                Fore.YELLOW +
                "Inventory is empty." +
                Style.RESET_ALL
            )

            return

        table = []

        for item in self.inventory:

            table.append([

                item.item_id,
                item.name,
                item.category,
                f"${item.price:.2f}",
                item.quantity,
                item.get_status()

            ])

        print(
            Fore.CYAN +
            "\n--- Current Inventory ---" +
            Style.RESET_ALL
        )

        print(
            tabulate(

                table,

                headers=[

                    "ID",
                    "Name",
                    "Category",
                    "Price",
                    "Quantity",
                    "Status"

                ],

                tablefmt="grid"

            )
        )

    # ===============================
    # SEARCH INVENTORY
    # ===============================

    def search_item(self):

        if not self.check_permission(PERM_VIEW):
            return

        try:

            search = input(
                "Enter item name, ID or category: "
            ).lower()

            results = []

            for item in self.inventory:

                if (

                    search in item.name.lower()

                    or

                    search in item.category.lower()

                    or

                    search == str(item.item_id)

                ):

                    results.append(item)

            if results:

                table = []

                for item in results:

                    table.append([

                        item.item_id,
                        item.name,
                        item.category,
                        item.quantity,
                        item.get_status()

                    ])

                print(

                    tabulate(

                        table,

                        headers=[

                            "ID",
                            "Name",
                            "Category",
                            "Quantity",
                            "Status"

                        ],

                        tablefmt="grid"

                    )

                )

            else:

                print(

                    Fore.YELLOW +

                    "No matching items found."

                    +

                    Style.RESET_ALL

                )

        except Exception as error:

            print(

                Fore.RED +

                str(error)

                +

                Style.RESET_ALL

            )

    # ===============================
    # INVENTORY SUMMARY
    # ===============================

    def inventory_summary(self):

        if not self.check_permission(PERM_VIEW):
            return

        total_items = len(self.inventory)

        total_quantity = 0

        total_value = 0

        low_stock = 0

        for item in self.inventory:

            total_quantity += item.quantity

            total_value += item.inventory_value()

            if item.quantity < 5:

                low_stock += 1

        print(

            Fore.CYAN +

            "\n--- Inventory Summary ---"

            +

            Style.RESET_ALL

        )

        print(
            f"Total Products: {total_items}"
        )

        print(
            f"Total Quantity: {total_quantity}"
        )

        print(
            f"Inventory Value: ${total_value:.2f}"
        )

        print(
            f"Low Stock Items: {low_stock}"
        )

        # ===============================
    # UPDATE INVENTORY ITEM
    # ===============================

    def update_item(self):

        if not self.check_permission(PERM_EDIT):
            return

        try:

            item_id = int(
                input("Enter item ID to update: ")
            )

            selected_item = None

            for item in self.inventory:

                if item.item_id == item_id:

                    selected_item = item
                    break

            if selected_item is None:

                print(
                    Fore.RED +
                    "Item not found."

                    +

                    Style.RESET_ALL
                )

                return

            print(
                "\nCurrent Item Information"
            )

            print(
                f"Name: {selected_item.name}"
            )

            print(
                f"Category: {selected_item.category}"
            )

            print(
                f"Price: ${selected_item.price}"
            )

            print(
                f"Quantity: {selected_item.quantity}"
            )

            print(
                "\n1. Update Name"
            )

            print(
                "2. Update Category"
            )

            print(
                "3. Update Price"
            )

            print(
                "4. Update Quantity"
            )

            choice = input(
                "Choose update option: "
            )

            if choice == "1":

                selected_item.name = input(
                    "New name: "
                )

            elif choice == "2":

                selected_item.category = input(
                    "New category: "
                )

            elif choice == "3":

                new_price = float(
                    input("New price: ")
                )

                if new_price < 0:

                    raise ValueError(
                        "Price cannot be negative."
                    )

                selected_item.price = new_price

            elif choice == "4":

                new_quantity = int(
                    input("New quantity: ")
                )

                if new_quantity < 0:

                    raise ValueError(
                        "Quantity cannot be negative."
                    )

                selected_item.quantity = new_quantity

            else:

                print(
                    Fore.RED +
                    "Invalid choice."

                    +

                    Style.RESET_ALL
                )

                return

            selected_item.update_status()

            print(

                Fore.GREEN +

                "Item updated successfully."

                +

                Style.RESET_ALL

            )

        except ValueError:

            print(

                Fore.RED +

                "Invalid input. Please enter correct values."

                +

                Style.RESET_ALL

            )

    # ===============================
    # DELETE INVENTORY ITEM
    # ===============================

    def delete_item(self):

        if not self.check_permission(PERM_DELETE):

            return

        try:

            item_id = int(

                input(
                    "Enter item ID to delete: "
                )

            )

            for item in self.inventory:

                if item.item_id == item_id:

                    confirmation = input(

                        f"Delete {item.name}? (yes/no): "

                    ).lower()

                    if confirmation == "yes":

                        self.inventory.remove(item)

                        print(

                            Fore.GREEN +

                            "Item deleted successfully."

                            +

                            Style.RESET_ALL

                        )

                    else:

                        print(
                            "Deletion cancelled."
                        )

                    return

            print(

                Fore.RED +

                "Item not found."

                +

                Style.RESET_ALL

            )

        except ValueError:

            print(

                Fore.RED +

                "Invalid ID."

                +

                Style.RESET_ALL

            )

    # ===============================
    # BITWISE STATUS DISPLAY
    # ===============================

    def show_bitwise_status(self):

        print(

            Fore.CYAN +

            "\n--- Bitwise Permission Demonstration ---"

            +

            Style.RESET_ALL

        )

        print(
            "Current Permission Flag:"
        )

        print(
            bin(self.user_permissions)
        )

        if self.user_permissions & PERM_VIEW:

            print(
                "✔ View Permission Enabled"
            )

        if self.user_permissions & PERM_ADD:

            print(
                "✔ Add Permission Enabled"
            )

        if self.user_permissions & PERM_EDIT:

            print(
                "✔ Edit Permission Enabled"
            )

        if self.user_permissions & PERM_DELETE:

            print(
                "✔ Delete Permission Enabled"
            )

        print(

            "\nBitwise operators used:"

        )

        print(
            "&  = Checking permissions"
        )

        print(
            "|  = Combining permissions"
        )

        print(
            "~  = Removing flags"
        )

    # ===============================
    # MAIN MENU
    # ===============================

    def run(self):

        print(

            Fore.MAGENTA +

            "==================================="

            +

            Style.RESET_ALL

        )

        print(

            Fore.MAGENTA +

            " INVENTORY & STOCK MANAGEMENT SYSTEM "

            +

            Style.RESET_ALL

        )

        print(

            Fore.MAGENTA +

            "==================================="

            +

            Style.RESET_ALL

        )

        while True:

            print(

                Fore.CYAN +

                """

MAIN MENU

1. View Inventory
2. Add New Item
3. Search Item
4. Update Item
5. Delete Item
6. Inventory Summary
7. Bitwise Demonstration
8. Exit

"""

                +

                Style.RESET_ALL

            )

            choice = input(
                "Select option: "
            )

            if choice == "1":

                self.view_inventory()

            elif choice == "2":

                self.add_item()

            elif choice == "3":

                self.search_item()

            elif choice == "4":

                self.update_item()

            elif choice == "5":

                self.delete_item()

            elif choice == "6":

                self.inventory_summary()

            elif choice == "7":

                self.show_bitwise_status()

            elif choice == "8":

                print(

                    Fore.GREEN +

                    "Thank you for using the system."

                    +

                    Style.RESET_ALL

                )

                break

            else:

                print(

                    Fore.RED +

                    "Invalid option. Try again."

                    +

                    Style.RESET_ALL

                )


# ===============================
# PROGRAM START
# ===============================
if __name__ == "__main__":

    system = InventorySystem()

    system.run()
