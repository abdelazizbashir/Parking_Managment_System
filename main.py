import tkinter as tk
from tkinter import messagebox
from slots import (
    create_slots,
    occupy_slot,
    release_slot,
    get_remaining_time,
    is_slot_suitable,
    calculate_fee,
    process_payment
)

# =========================================
# INITIAL SETUP
# =========================================

slots = create_slots()   # once at startup to build the parking lot, this returns a dictionary of 10 slots.
rate = 2                 # RM per hour


# =========================================
# HELPER FUNCTIONS
# =========================================

def clear_placeholder(event, entry, placeholder):
    """Clears placeholder text when user clicks input field"""
    if entry.get() == placeholder:
        entry.delete(0, tk.END)


# =========================================
# DISPLAY FUNCTION
# =========================================

def display_slots():
    """Display all parking slots with status and vehicle info"""
    output.delete("1.0", tk.END)

    output.insert(tk.END, "Slot\tType\t Status\t      Vehicle\t     Time\n")
    output.insert(tk.END, "--------------------------------------------------\n")

    # Loop through every slot in the slots dictionary.
    for slot_id, info in slots.items():
        # Determine icon and vehicle display. If the slot is occupied, show a car icon and the vehicle details.
        if info["status"] == "occupied":
            icon = "🚗"
            vehicle = f"  {info['vehicle']['type']}({info['vehicle']['plate']})"
        else:
            icon = "🟢"
            vehicle = "-"

        # Get remaining time
        remaining = get_remaining_time(info)

        # Print formatted row
        output.insert(
            tk.END,
            f"{slot_id}\t{info['size']}\t{icon} {info['status']}\t{vehicle}\t{remaining}\n"
        )

# =========================================
# BOOKING FUNCTION
# =========================================

def book_slot():
    """Handles booking logic"""
    try:
        # Get user input
        slot_id = int(entry_slot.get())
        hours = int(entry_hours.get())
        plate = entry_plate.get()
        owner = entry_owner.get()
        v_type = entry_type.get().lower()

        # Validation checks
        if slot_id not in slots:
            messagebox.showerror("Error", "Slot does not exist.")
            return

        if slots[slot_id]["status"] == "occupied":
            messagebox.showerror("Error", "Slot already occupied.")
            return

        # Check vehicle compatibility
        if not is_slot_suitable(slots[slot_id]["size"], v_type):
            messagebox.showerror("Error", "Slot not suitable for this vehicle type.")
            return
        #check owner name was actually entered
        if not owner or owner == "Owner Name":
            messagebox.showerror("Error", "Please enter an owner name.")
            return
        # Store vehicle data
        vehicle = {
            "plate": plate,
            "owner": owner,
            "type": v_type
        }

        # Calculate cost
        fee, rate = calculate_fee(slots[slot_id]["size"], hours)

        # Confirmation popup
        confirm = messagebox.askyesno(
            "Confirm Booking",
            f"Vehicle  : {v_type.upper()} | {plate}\n"
            f"Owner    : {owner}\n"
            f"Slot     : {slot_id} ({slots[slot_id]['size']})\n"
            f"Hours    : {hours}\n"
            f"Rate     : RM {rate}/hr\n"
            f"Est. Fee : RM {fee}\n\n"
            f"Confirm booking?"
        )


        # Final booking
        if confirm:
            occupy_slot(slots, slot_id, hours, vehicle)
            messagebox.showinfo("Success", "Slot booked successfully.")
            # Refresh the display so the newly occupied slot shows immediately
            display_slots()

    except ValueError:
        messagebox.showerror("Error", "Invalid input.")


# =========================================
# EXIT FUNCTION (release slot) (UPDATE)
# =========================================

from datetime import datetime

def exit_slot():
    try:
        slot_id = int(entry_exit.get())
        # check the slot number exists 
        if slot_id not in slots:
            messagebox.showerror("Error", "Slot does not exist.")
            return
        # check the slot is actually occupied before trying to release it.
        if slots[slot_id]["status"] == "free":
            messagebox.showerror("Error", "Slot already free.")
            return

        # GET SLOT DATA BEFORE RELEASING
        slot = slots[slot_id]

        start_time = slot["start_time"]
        vehicle = slot["vehicle"]

        # calculate actual time used
        elapsed_hours = (datetime.now().timestamp() - start_time) / 3600
        elapsed_hours = round(elapsed_hours, 2)

        # calculate fee based on actual time used and slot size (vehicle type)
        fee, rate = calculate_fee(slot["size"], elapsed_hours)

        # show result
        proceed =  messagebox.askyesno(
            "Payment Info",
            f"Vehicle: {vehicle['plate']}\n"
            f"Owner: {vehicle['owner']}\n"
            f"Slot      : {slot_id} ({slot['size']})\n"
            f"Time Parked: {elapsed_hours} hours\n"
            f"Rate      : RM {rate}/hr\n"
            f"Total Fee: RM {fee}"
            f"Proceed to payment?"
        )

        if not proceed:
            return
        # All checks passed and driver confirmed — open the payment popup
        open_payment_window(slot_id, fee)

    # Catch invalid input (e.g. letters typed in the slot number field)
    except ValueError:
        messagebox.showerror("Error", "Invalid input.")
# ==========================================
# PAYMENT POPUP WINDOW (UPDATE)
# ==========================================

def open_payment_window(slot_id, fee):

    # tk.Toplevel creates a new window that is a child of the main window.
    popup = tk.Toplevel(window)
    popup.title("Card Payment")
    popup.geometry("350x480")
    popup.configure(bg="#f0f8ff")

    # Prevent the user from resizing the payment popup
    popup.resizable(False, False)

    # grab_set() makes the popup modal — it locks the main window and forces the user to deal with payment before doing anything else.
    # The driver cannot click buttons on the main window until this closes.
    popup.grab_set()
    tk.Frame(popup, height=10, bg="#f0f8ff").pack()
    # --- Payment window title ---
    tk.Label(
        popup,
        text="💳 Card Payment",
        font=("Arial", 14, "bold"),
        bg="#f0f8ff"
    ).pack(pady=10)

    # Show the amount the driver needs to pay (READ ONLY).
    tk.Label(
        popup,
        text=f"Amount to pay: RM {fee}",
        font=("Arial", 11),
        bg="#f0f8ff",
        fg="#333333"
    ).pack(pady=4)

    # Card number input
    # The driver types their 16-digit card number here
    tk.Label(popup, text="Card Number (16 digits)", bg="#f0f8ff").pack()
    entry_card = tk.Entry(popup, width=30)
    entry_card.pack(pady=4)

    # Expiry date input
    # The driver types expiry in MMYY format
    tk.Label(popup, text="Expiry Date (MMYY)", bg="#f0f8ff").pack()
    entry_expiry = tk.Entry(popup, width=30)
    entry_expiry.pack(pady=4)

    # CVV input
    # show="*" masks the CVV digits as the driver types (basic security measure), but the actual value is still accessible normally via entry_cvv.get()
    tk.Label(popup, text="CVV (3 digits)", bg="#f0f8ff").pack()
    entry_cvv = tk.Entry(popup, width=30, show="*")
    entry_cvv.pack(pady=4)

    
    # Inline error label: Starts empty and only shows text if payment validation fails, it lives inside the popup so the driver sees the error and can retry
    error_label = tk.Label(popup, text="", fg="red", bg="#f0f8ff", wraplength=280)
    error_label.pack(pady=4)


    # Payment attempt function: Defined inside open_payment_window so it can directly access: (entry_card, entry_expiry, entry_cvv, error_label, slot_id, and fee), from the enclosing scope without passing them as arguments
    def attempt_payment():

        # Read and strip whitespace from all three card detail fields
        card_number = entry_card.get().strip()
        expiry      = entry_expiry.get().strip()
        cvv         = entry_cvv.get().strip()
        
        # Pass all details to process_payment() in slots.py for validation.
        # Returns two values:
        # success → True if all checks passed, False if any check failed
        # message → string describing the result (approval details or error reason)
        
        success, message = process_payment(fee, card_number, expiry, cvv)

        if success:
            # Payment approved — execute in this exact order:
            # 1. release_slot() wipes the slot data and marks it as free
            # 2. popup.destroy() closes the payment window
            # 3. Show the approval confirmation message to the driver
            # 4. Refresh the main display so the freed slot shows immediately
            
            release_slot(slots, slot_id)
            popup.destroy()
            messagebox.showinfo("Payment Approved", message)
            display_slots()

        else:
            # Payment failed — update the error label inside the popup.
            # The popup stays open so the driver can fix their details
            # and click Pay Now again without restarting the whole flow.
            error_label.config(text=message)

    # Pay Now button
    # Triggers attempt_payment() each time it is clicked
    tk.Button(
    popup,
    text="💳 Pay Now",
    bg="#3D9441",        
    fg="white",
    font=("Arial", 11, "bold"),
    width=18,
    height=2,
    relief="raised",
    bd=3,
    command=attempt_payment
    ).pack(pady=10)

    # Cancel button 
    # popup.destroy() closes the payment window without processing anything.
    # The slot remains occupied — no payment was made, no slot was released.
    tk.Button(
    popup,
    text="Cancel",
    bg="#D32F2F",          # darker red (more professional)
    fg="white",
    font=("Arial", 11, "bold"),
    width=18,
    height=2,
    relief="raised",
    bd=3,
    command=popup.destroy
    ).pack(pady=10)
# =========================================
# GUI LAYOUT
# =========================================

window = tk.Tk()
window.title("Parking System")
window.geometry("550x600")
window.configure(bg="#f0f8ff")


# ---------- TITLE ----------
title = tk.Label(
    window,
    text="🚗 Parking System 🚗",
    font=("Arial", 18, "bold"),
    bg="#f0f8ff"
)
title.pack(pady=10)


# ---------- VIEW BUTTON ----------

btn_view = tk.Button(
    window,
    text="View Slots",
    bg="#4CAF50",
    fg="white",
    command=display_slots
)
btn_view.pack(pady=5)


# =========================================
# BOOKING SECTION
# =========================================

tk.Label(window, text="--- Book Slot ---", bg="#f0f8ff").pack(pady=5)
# Slot number field — expects an integer between 1 and 10
entry_slot = tk.Entry(window, fg="gray", width=30)
entry_slot.insert(0, "Enter Slot Number")
entry_slot.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_slot, "Enter Slot Number"))
entry_slot.pack(pady=2)
# Hours field — expects a positive integer representing the booked duration
entry_hours = tk.Entry(window, fg="gray", width=30)
entry_hours.insert(0, "Enter Hours")
entry_hours.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_hours, "Enter Hours"))
entry_hours.pack(pady=2)
# Plate number field — free text, validated to not be empty on booking.
entry_plate = tk.Entry(window, fg="gray", width=30)
entry_plate.insert(0, "Plate Number")
entry_plate.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_plate, "Plate Number"))
entry_plate.pack(pady=2)
# Owner name field
entry_owner = tk.Entry(window, fg="gray", width=30)
entry_owner.insert(0, "Owner Name")
entry_owner.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_owner, "Owner Name"))
entry_owner.pack(pady=2)
# Vehicle type field — expects "bike", "car", or "truck"
entry_type = tk.Entry(window, fg="gray", width=30)
entry_type.insert(0, "Vehicle Type (bike/car/truck)")
entry_type.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_type, "Vehicle Type (bike/car/truck)"))
entry_type.pack(pady=2)

btn_book = tk.Button(
    window,
    text="Book Slot",
    bg="#2196F3",
    fg="white",
    command=book_slot
)
btn_book.pack(pady=5)


# ==========================================
# RELEASE SECTION
# ==========================================

tk.Label(window, text="--- Exit Parking ---", bg="#f0f8ff").pack(pady=5)

# Slot number field for the exit flow — expects an occupied slot number
entry_exit = tk.Entry(window, fg="gray")
entry_exit.insert(0, "Enter Slot Number")
entry_exit.bind("<FocusIn>", lambda e: clear_placeholder(e, entry_exit, "Enter Slot Number"))
entry_exit.pack(pady=2)

# Release Slot button — triggers exit_slot() which leads into the payment popup
tk.Button(
    window,
    text="Release Slot",
    bg="#f44336",
    fg="white",
    command=exit_slot
).pack(pady=5)


# ==========================================
# OUTPUT DISPLAY
# ==========================================

# Text widget used to display the slots table.
# height=15 → 15 lines visible at a time
# width=60  → 60 characters wide
# bg and fg set the background and text colour of the text box
output = tk.Text(window, height=15, width=60, bg="white", fg="black")
output.pack(pady=10)


# ==========================================
# RUN THE APP
# ==========================================

# window.mainloop() starts the Tkinter event loop, this keeps the window open and continuously listens for user interactions

window.mainloop()