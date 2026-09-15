"""
Variables and Simple Data Types
"""

# Python always keeps track of the current value of a variable
message = "Hello Python World!"
print(message)

message = "Hello Python Crash Course World!"
print(message)

# Don't forget about the f
first_name = "naoya"
last_name = "todou"
full_name = f"{first_name} {last_name}"
full_name = full_name.title()
print(full_name)

# Stupid whitespace
current_language = "python "
print(current_language.rstrip())  # removes the trailing whitespace TEMPORARILY

# Remove whitespace permanently
current_language = current_language.rstrip()
print(current_language)

# Remove prefixes/suffixes
filename = "python_notes.txt"
print(filename.removesuffix(".txt"))

manga_url = "https://example.com/manga/eleceed"
print(manga_url.removeprefix("https://"))
