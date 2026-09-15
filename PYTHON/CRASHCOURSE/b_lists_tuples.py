"""
Lists and Tuples
"""

# Lists itself is pretty familiar, but it's mutable so practice how to modify it

# In-place update
rpg_games = ["Final Fantasy", "Dragon Quest", "Persona"]
rpg_games[0] = "Pokemon"
print(rpg_games)

# Append method
rpg_games.append("Final Fantasy")
print(rpg_games)

"""
To delete an item from a list, use the del statement. Example: del rpg_games[0]
Lists are most commonly used because the data the user enters is typically not known until after the program is running.
"""

# Insert to a specific index
rpg_games.insert(2, "Star Ocean")
print(rpg_games)

# The foreign one: pop() method
# The default behavior is to remove the last item from the list
nintendo_consoles = ["NES", "SNES", "N64", "Wii", "Switch", "Switch 2"]
latest_console = nintendo_consoles.pop()
print(latest_console)  # outputs the string 'Switch 2'
print(type(latest_console))
