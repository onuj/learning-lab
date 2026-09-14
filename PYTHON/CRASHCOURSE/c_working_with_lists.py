'''
Working with Lists
'''

# Slice 
martial_arts = ['Judo', 'Brazilian Jiu-Jitsu', 'Wrestling', 'Boxing', 'Muay Thai']

# WRONG WAY
# for martial_art in martial_arts:
#     print(martial_art[:3].title())

# CORRECT WAY
print("\nMartial arts I've practiced at least once:")
for martial_art in martial_arts[:3]:
    print(martial_art.title())

# To copy a list just assign a new variable with original list content
martial_arts_copy = martial_arts[:]

print("\nMartial arts I've never practiced:")
unknown_arts = martial_arts[-2:]
print(unknown_arts)

# Fun list comprehension example
squares = [value**2 for value in range(2, 11)]
print("\nSquares of numbers from 2 to 10:")
print(squares)
