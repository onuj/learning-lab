"""
Dictionaries
"""

# Here's a simple dictionary
games = {
    "Persona 1": "Incomplete",
    "Persona 2": "Incomplete",
    "Persona 3": "Complete",
    "Persona 4": "Complete",
    "Persona 5": "Complete",
}

# To add new key-value pairs, just declare it
games["Pokemon Red"] = "Complete"
games["Pokemon Gold"] = "Complete"

for game, status in games.items():
    print(f"Status for {game} is: {status}")

# Use the del keyword to delete the key in a dictionary, which will delete the key-value pair as a whole.
# Issue with using keys to get value is that if key doesn't exist, program will produce error.
