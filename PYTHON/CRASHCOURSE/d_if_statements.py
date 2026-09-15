"""
if statements
"""

# Example if statement
games_completed = ["Persona 3", "Persona 4", "Persona 5"]
game = "Persona 1"
if game not in games_completed:
    print(f"You have not beatned {game} yet. Go back to the roots!")

recent_game = "Persona 5"
if recent_game in games_completed:
    print(f"You have beaten {recent_game}! You are up to date with Persona series!")

# Example if-else statement
age = 35
if age >= 18:
    print("Let's go smoke a cigar!")
else:
    print("When you're old enough, let's smoke a cigar!")

# Ultimate if-elif-else statement
age = 35
if age < 5:
    price = 0
elif age < 50:
    price = 40
elif age < 65:
    price = 20
else:
    price = 10

print(f"Your admission cost is ${price}.")

# Using multiple lists
available_toppings = [
    "mushrooms",
    "olives",
    "green peppers",
    "pepperoni",
    "pineapple",
    "extra cheese",
]
requested_toppings = ["pepperoni", "sausage", "extra cheese"]

for requested_topping in requested_toppings:
    if requested_topping in available_toppings:
        print(f"Adding {requested_topping}.")
    else:
        print(f"Sorry, we don't have {requested_topping}.")
