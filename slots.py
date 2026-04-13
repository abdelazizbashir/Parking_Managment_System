# slots.py
from datetime import datetime

RATES = {
    "small": 1.00,    # bikes
    "medium": 2.00,   # cars
    "large": 3.50     # trucks
}

def create_slots():
    """
    Creates 10 parking slots with different sizes
    """
    slots = {}

    for i in range(1, 11):

        # assign size based on slot number
        if i <= 3:
            size = "small"   # bikes
        elif i <= 7:
            size = "medium"  # cars
        else:
            size = "large"   # trucks

        # initialize slot data
        slots[i] = {
            "status": "free",      # free or occupied
            "hours": 0,            # booked duration
            "size": size,          # slot size
            "vehicle": None,       # vehicle info
            "start_time": None     # time when parked
        }

    return slots

def get_free_slots(slots):
    """
    Returns a list of all available (free) slots
    """
    free = []
    for slot_id, info in slots.items():
        if info["status"] == "free":
            free.append(slot_id)
    return free

def is_slot_suitable(slot_size, vehicle_type):
    """
    Returns a list of all available (free) slots, and check if the slot size is suitable for the vehicle type
    """
    if vehicle_type == "bike" and slot_size == "small":
        return True
    if vehicle_type == "car" and slot_size in ["medium", "large"]:
        return True
    if vehicle_type == "truck" and slot_size == "large":
        return True
    return False


def occupy_slot(slots, slot_id, hours, vehicle):
    """
    Marks a slot as occupied and stores vehicle details
    """
    slots[slot_id]["status"] = "occupied"
    slots[slot_id]["hours"] = hours
    slots[slot_id]["vehicle"] = vehicle

    # store current time for tracking duration
    slots[slot_id]["start_time"] = datetime.now().timestamp()


def release_slot(slots, slot_id):
    """
    Frees a slot and resets its data wich is called when the vehicle leaves the parking lot, and the payment is processed.
    """
    slots[slot_id] = {
        "status": "free",
        "hours": 0,
        "size": slots[slot_id]["size"],
        "vehicle": None,
        "start_time": None
    }

def get_remaining_time(slot):
    """
    Calculates remaining parking time for a slot
    """
    # if slot is free → no time
    if slot["status"] == "free":
        return "-"

    start = slot.get("start_time", 0)
    hours = slot["hours"]

    # calculate time passed
    elapsed = (datetime.now().timestamp() - start) / 3600
    remaining = hours - elapsed

    # check if time finished
    if remaining <= 0:
        return "Time expired"
    else:
        return f"{round(remaining, 2)} hrs left"    
    
# Code Updated: 2026-04-13

# Calculate Fees based on elapsed time and slot size (vehicle type)
def calculate_fee(size, elapsed_hours):
    rate = RATES.get(size, 2.00)        # get rate for this slot size
    fee  = round(rate * elapsed_hours, 2)   # multiply by actual time used
    return fee, rate

# Process card payment.
def process_payment(fee, card_number, expiry, cvv):
    # card number: digits only, exactly 16 ---
    card_number = card_number.replace(" ", "")
    if not card_number.isdigit() or len(card_number) != 16:
        return False, "Payment failed: Card number must be exactly 16 digits."

    # expiry: digits only, exactly 4 digits (MMYY) ---
    expiry = expiry.replace(" ", "")
    if not expiry.isdigit() or len(expiry) != 4:
        return False, "Payment failed: Expiry must be exactly 4 digits (MMYY)."

    # CVV: digits only, exactly 3
    if not cvv.isdigit() or len(cvv) != 3:
        return False, "Payment failed: CVV must be exactly 3 digits."

    # all checks passed → approve 
    message = (
        f"Payment approved!\n"
        f"Amount charged : RM {fee}\n"
    )
    return True, message
