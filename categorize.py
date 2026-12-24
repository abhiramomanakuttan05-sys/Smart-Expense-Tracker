CATEGORIES = {
    "Food": ["food", "swiggy", "zomato", "lunch", "dinner", "breakfast", "tea", "coffee", "hotel", "restaurant", "pizza", "burger", "bakery", "groceries", "vegetables", "milk"],
    "Transport": ["bus", "auto", "taxi", "uber", "ola", "petrol", "diesel", "train", "metro", "flight", "parking", "rapido"],
    "Entertainment": ["movie", "netflix", "prime", "spotify", "game", "youtube", "concert", "cricket", "play"],
    "Shopping": ["shirt", "shoe", "dress", "amazon", "flipkart", "myntra", "clothes", "watch", "mobile", "earphone"],
    "Bills": ["rent", "bill", "electricity", "wifi", "recharge", "internet", "water", "gas", "emi", "loan"],
    "Health": ["doctor", "hospital", "medicine", "pharmacy", "medical", "gym", "fitness"],
    "Education": ["book", "course", "college", "fees", "tuition", "exam", "udemy", "coursera"],
}

def auto_categorize(note):
    note_lower = note.lower()
    for category, keywords in CATEGORIES.items():
        for keyword in keywords:
            if keyword in note_lower:
                return category
    return "Other"

def get_all_categories():
    return list(CATEGORIES.keys()) + ["Other", "Income"]

if __name__ == "__main__":
    tests = ["Swiggy lunch", "Auto fare to college", "Netflix subscription", "Amazon shirt", "Electricity bill", "Doctor visit"]
    for t in tests:
        print(f"{t} -> {auto_categorize(t)}")