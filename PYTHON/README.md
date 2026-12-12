# Python

Two tracks: language fundamentals, and practice data for the kind of scripting I do in operations work.

## CRASHCOURSE

I am working through *Python Crash Course* by Eric Matthes. Each chapter gets one script of my own examples and one notes file that summarizes the concepts.

| Chapter | Script | Notes |
|---------|--------|-------|
| Variables and simple data types | [`a_var_datatypes.py`](CRASHCOURSE/a_var_datatypes.py) | [notes](CRASHCOURSE/notes/a_var_datatypes.md) |
| Lists and tuples | [`b_lists_tuples.py`](CRASHCOURSE/b_lists_tuples.py) | [notes](CRASHCOURSE/notes/b_lists_tuples.md) |
| Working with lists | [`c_working_with_lists.py`](CRASHCOURSE/c_working_with_lists.py) | [notes](CRASHCOURSE/notes/c_working_with_lists.md) |
| if statements | [`d_if_statements.py`](CRASHCOURSE/d_if_statements.py) | [notes](CRASHCOURSE/notes/d_if_statements.md) |
| Dictionaries | [`e_dictionaries.py`](CRASHCOURSE/e_dictionaries.py) | [notes](CRASHCOURSE/notes/e_dictionaries.md) |
| Nesting | [`f_nesting.py`](CRASHCOURSE/f_nesting.py) | [notes](CRASHCOURSE/notes/f_nesting.md) |

[`python_crash_course_letter.pdf`](CRASHCOURSE/notes/python_crash_course_letter.pdf) is the same notes and code as a single printable handout.

The scripts have no dependencies. Run any of them with `python CRASHCOURSE/a_var_datatypes.py`.

## SCRIPTING

This track is just getting started. So far it holds the practice data, and the exercise scripts come next.

[`make_samples.py`](SCRIPTING/make_samples.py) generates a `samples/` folder of realistic but fake operations data: web access logs, application and auth logs, server inventories, cost reports, Kubernetes pod listings, `.env` files, and a directory tree of old log files. It uses a fixed random seed, so the output is the same on every run. The generated files are committed in [`SCRIPTING/samples/`](SCRIPTING/samples/).

All hostnames and IP addresses in the samples are invented or come from ranges reserved for documentation.
