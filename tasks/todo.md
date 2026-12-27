Build a polished to-do app as ONE self-contained index.html (inline CSS and JS, no external files). UI text in Korean.
Requirements:
R1 input[data-testid=new-task]: Enter adds a task to the end of the list and clears the input. Blank or whitespace-only text is ignored.
R2 each task is [data-testid=task] and contains [data-testid=task-text], a checkbox [data-testid=toggle] and a button [data-testid=delete].
R3 buttons [data-testid=filter-all], [data-testid=filter-active], [data-testid=filter-done] show only matching tasks (others are not in the DOM or not visible).
R4 [data-testid=remaining] contains only the number of unfinished tasks.
R5 double-clicking task-text shows input[data-testid=edit] with the current text. Enter saves, Escape cancels.
R6 tasks can be reordered by HTML5 drag and drop: dropping a task onto another one puts it at that task's position.
R7 tasks, done states and order survive a page reload (localStorage).
R8 Ctrl+Z outside an input restores the last deleted task at its original position.
R9 reordering while a filter is active never loses hidden tasks.
R10 task text is shown literally, HTML in it is never interpreted.
R11 no horizontal scrolling at 390px width.
Design: modern, clear hierarchy, comfortable spacing, hover and focus states, an empty state.

Write the result to index.html in this folder.
