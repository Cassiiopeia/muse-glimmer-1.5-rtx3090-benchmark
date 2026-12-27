Write a Python 3 module calendar_book.py (standard library only). Times are naive datetime objects. Intervals are half-open [start, end).
class Conflict(Exception)
class Book:
F1 add(title, start, end) -> int id (1, 2, 3, ...). ValueError when end <= start. Raise Conflict when it overlaps an existing event. Touching events are allowed. A failed call uses up no id.
F2 remove(id) -> None. KeyError when the id is unknown. Ids are never reused.
F3 move(id, new_start) -> None. Keeps the duration. Conflict when it overlaps ANOTHER event (its own old time does not count); then nothing changes.
F4 add_weekly(title, start, end, count) -> list of ids, one event per week. All or nothing: on any conflict add nothing and use up no id. ValueError when count < 1 or end <= start. Occurrences may also conflict with each other when an event is longer than a week.
F5 events(start, end) -> list of (id, title, start, end) that overlap [start, end), sorted by start.
F6 free(start, end, minutes) -> list of (start, end) gaps inside [start, end), clipped to it, at least `minutes` long, sorted. Touching events leave no gap.
F7 undo() -> bool. Reverts the last successful add, add_weekly, remove or move as one step, repeatedly. False when nothing is left. An undone remove restores the same id. Undoing an add does not make its id available again.
