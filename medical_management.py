import json
import random
import string
from pathlib import Path
from datetime import datetime
from datetime import timedelta

class Medical:
    database = "medical.json"
    data = {"medicines": [] , "customers": []}

    # Load existing data from json, or create the json file if it does not exist.
    if Path(database).exists():
        with open(database, "r") as f:
            content = f.read().strip()   # .strip() removes extra spaces
            if content:
                data = json.loads(content)
    else:
        with open(database, "w") as f:
            json.dump(data, f, indent=4)

    @classmethod
    def save_data(cls):
        with open(cls.database,"w") as f:
            json.dump(cls.data,f,indent=4,default=str)

    def gen_id(Prefix = "MED"):
        random_id = ""
        for i in range(4):
            random_id += random.choice(string.ascii_uppercase + string.digits)

        return Prefix + "-" + random_id



    def add_medicine(self):
        name = input("Medicine name: ").strip()
        batch = input("Batch no: ").strip()
        quantity = int(input("Quantity: "))
        mrp = float(input("MRP: "))
        expiry = input("Expiry (YYYY-MM-DD): ")

    # Validation
        if not name or quantity <= 0 or mrp <= 0:
            print("Invalid input!")
            return
        if datetime.strptime(expiry, "%Y-%m-%d") <= datetime.now():
            print("Medicine is already expired!")
            return

    # Batch exists? Then only increase the quantity.
        for med in Medical.data["medicines"]:
            if med["name"].lower()==name.lower() and med["batch"].lower()==batch.lower():

                if med["expiry"] != expiry:
                    print("Same batch cannot have a different expiry! Use a new batch number.")
                    return

                if med["mrp"] != mrp:
                    print(f"Old MRP: {med["mrp"]} , New MRP: {mrp}")
                    choose = input("Update MRP to the new price? (y/n): ").lower()
                    if choose == "y":
                        med["mrp"] = mrp

                med["quantity"]+=quantity
                Medical.save_data()
                print("Batch found, quantity updated.")
                return

    # Otherwise create a new medicine record.
        medicine = {
            "id" : Medical.gen_id(),
            "name" : name,
            "batch" : batch,
            "quantity" : quantity,
            "mrp" : mrp,
            "expiry" : expiry,
            "added_on" : datetime.now().strftime("%Y-%m-%d %H:%M:%S") 
        }

        Medical.data["medicines"].append(medicine)
        Medical.save_data()
        print("Medicine added successfully!")



    def list_medicine(self):
        if not  Medical.data["medicines"]:
            print("Sorry! There is no any stock of medicine.")
            return

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Quantity':<10} {'MRP':<10}   Expiry")
        print("-"*85)
        for m in Medical.data["medicines"]:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<12} {m['expiry']}")
            print()



    def search_medicine(self):
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of medicine.")
            return 

        medicine_name = input("Enter the medicine name to search: ").strip().lower()

        if not medicine_name:
            print("please enter the medicine name.")
            return

        found = [m for m in Medical.data["medicines"] if medicine_name in m['name'].lower()]

        if not found:
            print("No medicine found")
            return

        found.sort(key=lambda m: m['expiry'])  # Sort so that near expiry item comes first.

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Quantity':<10} {'MRP':<10}   Expiry")
        print("-"*85)
        for m in found:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<12} {m['expiry']}")
            print()



    def sell_medicine(self):
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of medicine.")
            return

        keyword = input("Enter medicine name to sell: ").strip().lower()

        # only batches that match , have stock, and are not expired.
        today = datetime.now()
        available = [m for m in Medical.data["medicines"] if keyword in m["name"].lower()
                     and m["quantity"]>0 and datetime.strptime(m["expiry"], "%Y-%m-%d") > today
                    ]

        if not available:
            print("No sellable stock found (Out of stock or expired).")
            return

        available.sort(key = lambda m: m["expiry"])  # Near expiry to sell first.

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Quantity':<10} {'MRP':<10}   Expiry")
        print("-"*85)
        for m in available:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<12} {m['expiry']}")
            print()

        med_id = input("\nEnter ID of the batch to sell: ").strip()

        medicine = None
        for m in available:
            if m["id"] == med_id:
                medicine = m
                break
            

        if medicine == None:
            print("Invalid ID!")
            return

        try:
            qty = int(input("Enter quantity to sell: "))
        except ValueError:
            print("Please enter a number!")
            return

        if qty>medicine["quantity"]:
            print(f"Only {medicine["quantity"]} is available in this batch!")
            return

        if qty <=0:
            print("Quantity must be greater than 0!")

        medicine["quantity"] -= qty            
        Medical.save_data()

        subtotal = qty * medicine["mrp"]

        # Discount
        try:
            discount = float(input("Enter discount % (0 if none): "))
        except ValueError:
            print("Invalid discount, no discount applied.")
            discount = 0

        if discount < 0 or discount > 20:
            print("Discount must be between 0 and 100, no discount applied.")
            discount = 0

        discount_amount = subtotal * discount / 100
        final_total = subtotal - discount_amount

        print("\n------------- BILL -------------")
        print(f"Medicine : {medicine['name']}")
        print(f"Batch    : {medicine['batch']}")
        print(f"Quantity : {qty}")
        print(f"MRP      : {medicine['mrp']:.2f}")
        print(f"Subtotal : {subtotal:.2f}")
        print(f"Discount : {discount}% (-{discount_amount:.2f})")
        print("--------------------------------")
        print(f"Total    : {final_total:.2f}")
        print("--------------------------------") 
        print("-----Thank You For Shoping-----")
        print("-----Keep Visiting Us-----")
        print("-"*25)

        cust_phone = input("Customer phone (Enter to skip): ").strip()

        for c in Medical.data["customers"]:
            if c["phone"] == cust_phone:
                c["purchases"].append({
                    "medicine": medicine["name"],
                    "batch": medicine["batch"],
                    "quantity": qty,
                    "MRP": medicine["mrp"],
                    "Paid": round(final_total,2),
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            break

        Medical.save_data()



    def show_expired(self):
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of this medicine.")
            return

        today = datetime.now()
        expired = [m for m in Medical.data["medicines"] if datetime.strptime(m["expiry"], "%Y-%m-%d") <= today]

        if not expired:
            print("No expired medicines.")
            return

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Quantity':<10} {'MRP':<10}   Expiry")
        print("-"*85)
        for m in expired:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<12} {m['expiry']}")
            print()


    def show_near_expired(self):
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of this medicine.")
            return

        today = datetime.now()
        limit = today + timedelta(days=30)

        near = [m for m in Medical.data["medicines"]
                if today < datetime.strptime(m["expiry"], "%Y-%m-%d") <= limit]

        if not near:
            print("No medicine expiring in the next 30 days.")

        near.sort(key=lambda m:m["expiry"])

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Quantity':<10} {'MRP':<10}   Expiry")
        print("-"*85)
        for m in near:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<12} {m['expiry']}")
            print()



    def update_stock(self):
        
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of medicine.")
            return

        keyword = input("Enter medicine name to update: ").strip().lower()

        found = [m for m in Medical.data["medicines"] if keyword in m["name"].lower()]

        if not found:
            print("No medicine found.")
            return

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Qty':<10} {'MRP':<10} Expiry")
        print("-" * 80)
        for m in found:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<10} {m['expiry']}")

        med_id = input("\nEnter ID of the batch to update: ").strip()
        medicine = next((m for m in found if m["id"] == med_id), None)

        if medicine is None:
            print("Invalid ID!")
            return

        if datetime.strptime(medicine["expiry"], "%Y-%m-%d") <= datetime.now():
            print("This batch is expired, cannot add stock!")
            return

        try:
            qty = int(input("Enter quantity to add: "))
        except ValueError:
            print("Please enter a number!")
            return

        if qty <= 0:
            print("Quantity must be greater than 0!")
            return

        new_mrp = input("New MRP(press enter to keep same):").strip()
        if new_mrp:
            medicine["mrp"] = float(new_mrp)

        medicine["quantity"] += qty
        Medical.save_data()
        print(f"Stock updated! New quantity: {medicine['quantity']}")



    def delete_medicine(self):
        if not Medical.data["medicines"]:
            print("Sorry! There is no any stock of medicine.")
            return

        keyword = input("Enter medicine name to delete: ").strip().lower()

        found = [m for m in Medical.data["medicines"] if keyword in m["name"].lower()]

        if not found:
            print("No medicine found.")
            return

        print(f"{'ID':<12} {'Name':<24} {'Batch':<12} {'Qty':<10} {'MRP':<10} Expiry")
        print("-" * 80)
        for m in found:
            print(f"{m['id']:<12} {m['name'][:23]:<24} {m['batch'][:12]:<12} {m['quantity']:<10} {m['mrp']:<10} {m['expiry']}")

        med_id = input("\nEnter ID of the batch to delete: ").strip()
        medicine = next((m for m in found if m["id"] == med_id), None)

        if medicine is None:
            print("Invalid ID!")
            return

        confirm = input(f"Delete {medicine['name']} (Batch {medicine['batch']})? (y/n): ").lower()

        if confirm != "y":
            print("Delete cancelled.")
            return

        Medical.data["medicines"].remove(medicine)
        Medical.save_data()
        print("Medicine deleted successfully!")



    def add_customer(self):
        name = input("Customer name: ").strip()
        phone = input("Phone number: ").strip()

        if not name or not phone.isdigit():
            print("Invalid input!")
            return

        customer = {
            "id": Medical.gen_id(Prefix = "CUS"),
            "name": name,
            "phone": phone,
            "purchases": []
    }
        Medical.data["customers"].append(customer)
        Medical.save_data()
        print("Customer added successfully!")



    def list_customer(self):
        
        if not Medical.data["customers"]:
            print("No customers found.")
            return

        print(f"{'ID':<10} {'Name':<20} {'Phone':<14} Purchases")
        print("-" * 55)
        for c in Medical.data["customers"]:
            print(f"{c['id']:<10} {c['name'][:19]:<20} {c['phone']:<14} {len(c['purchases'])}")



    def view_customer(self):
        phone = input("Enter customer phone number: ").strip()

        customer = next((c for c in Medical.data["customers"] if c["phone"] == phone), None)

        if customer is None:
            print("Customer not found.")
            return

        print("\n=========== CUSTOMER RECORD ===========")
        print(f"ID    : {customer['id']}")
        print(f"Name  : {customer['name']}")
        print(f"Phone : {customer['phone']}")
        print("-"*70)

        if not customer["purchases"]:
            print("No purchases yet.")
            return

        print(f"{'Date':<20} {'Medicine':<20} {'Batch':<10} {'Qty':<5} {'MRP':<7} Paid")
        print("-" * 72)

        grand_total = 0
        for p in customer["purchases"]:
            print(f"{p['date']:<20} {p['medicine'][:19]:<20} {p['batch']:<10} {p['quantity']:<5} {p['MRP']:<7} {p["Paid"]:.2f}")
            grand_total += p["Paid"]

        print("-" * 72)
        print(f"Total purchases: {len(customer['purchases'])}   Total spent: {grand_total:.2f}")

        

    def print_customer_details(self):
        phone = input("Enter customer phone number: ").strip()

        customer = next((c for c in Medical.data["customers"] if c["phone"] == phone), None)

        if customer is None:
            print("Customer not found.")
            return

        lines = []
        lines.append("=" * 70)
        lines.append("MEDICAL STORE - CUSTOMER PURCHASE REPORT")
        lines.append(f"Generated on : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 70)
        lines.append(f"Customer ID  : {customer['id']}")
        lines.append(f"Name         : {customer['name']}")
        lines.append(f"Phone        : {customer['phone']}")
        lines.append("-" * 75)

        if not customer["purchases"]:
            lines.append("No purchases yet.")
        else:
            lines.append(f"{'Date':<20} {'Medicine':<20} {'Batch':<10} {'Qty':<5} {'MRP':<10} Paid")
            lines.append("-" * 75)

            grand_total = 0
            for p in customer["purchases"]:
                lines.append(
                    f"{p['date']:<20} {p['medicine'][:19]:<20} {p['batch']:<10} "
                    f"{p['quantity']:<5} {p['MRP']:<10.2f} {p['Paid']:.2f}"
                )
                grand_total += p["Paid"]

            lines.append("-" * 75)
            lines.append(f"Total purchases: {len(customer['purchases'])}    Total spent: {grand_total:.2f}")

        lines.append("=" * 70)

        report = "\n".join(lines)
        print(report)

        filename = f"customer_{phone}.txt"
        with open(filename, "w") as f:
            f.write(report)

        print(f"\nReport saved as {filename}")

        


calling = Medical()


while(True):
    print("="*50)
    print("Medical Management System")
    print("="*50)

    print("1. Add Medicine")
    print("2. List All Medicines")
    print("3. Search Medicine")
    print("4. Sell Medicine")
    print("5. Show Expired Medicines")
    print("6. Show Near-Expiry Medicines")
    print("7. Update Stock")
    print("8. Delete Medicine")
    print("9. Add Customer")
    print("10. List Customer")
    print("11. View Customer")
    print("12. Print Customer Details")
    print("0. Exit the portal")
    print("-"*60)

    choice = input("Enter an option: ")
    print("-"*60)

    if choice == "1":
        calling.add_medicine()

    if choice == "2":
        calling.list_medicine()

    if choice == "3":
        calling.search_medicine()

    if choice == "4":
        calling.sell_medicine()

    if choice == "5":
        calling.show_expired()

    if choice == "6":
        calling.show_near_expired()

    if choice == "7":
        calling.update_stock()

    if choice == "8":
        calling.delete_medicine()

    if choice == "9":
        calling.add_customer()

    if choice == "10":
        calling.list_customer()

    if choice == "11":
        calling.view_customer()

    if choice == "12":
        calling.print_customer_details()

    if choice == "0":
        print("Have a nice day!")
        break

