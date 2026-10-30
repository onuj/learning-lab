# A. Variables and Simple Data Types

Source: `a_var_datatypes.py`

## Variables hold the latest value

- A variable is a label pointing at a value.
- Re-assigning replaces the old value; Python always uses the most recent one.

```python
message = "Hello Python World!"
message = "Hello Python Crash Course World!"
print(message)  # the second string
```

## f-strings

- Put `f` before the quotes to insert variables inside `{}`.
- Forgetting the `f` prints the braces literally.

```python
full_name = f"{first_name} {last_name}"
```

## String case methods

- `.title()` - Capitalize Each Word
- `.upper()` / `.lower()` - all caps / all lowercase
- Methods return a NEW string; re-assign to keep the result.

## Stripping whitespace

- `.rstrip()` right side, `.lstrip()` left side, `.strip()` both sides.
- Stripping is temporary unless you re-assign the variable.

```python
print(lang.rstrip())   # temporary
lang = lang.rstrip()   # permanent
```

## Removing prefixes / suffixes

- `.removeprefix("x")` and `.removesuffix("x")` (Python 3.9+).
- Also return a new string; the original is unchanged.

```python
"notes.txt".removesuffix(".txt")  # 'notes'
"https://a.com".removeprefix("https://")
# 'a.com'
```

## Key takeaways

- Strings are immutable: every method returns a copy.
- Use f-strings for building text.
- Clean user input with `strip()` before comparing it.
