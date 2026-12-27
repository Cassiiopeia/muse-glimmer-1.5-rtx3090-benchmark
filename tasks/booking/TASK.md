reference.html is an existing screen of our app. Build a NEW screen of the same app, booking.html: a reservation page for a small pottery studio. It must look as if the same designer made it: same colours, spacing, type sizes, corner radii, cards, buttons and mood. One self-contained file, no external files, UI text in Korean. Do not copy the content of the reference.
U1 [data-testid=title] is the h1, with a short line below it. The page has the same width, outer padding and heading distance as the reference.
U2 [data-testid=class-card]: exactly 3 class cards in a 3-column grid (name, length, price, remaining seats). Clicking one selects it: it alone gets aria-pressed="true" and is clearly highlighted. The first is selected at the start. Usable with the keyboard.
U3 [data-testid=slot]: buttons for at least 6 times. At least one is sold out and disabled, and looks disabled. Selecting works as in U2; nothing is selected at the start.
U4 [data-testid=minus], [data-testid=count], [data-testid=plus]: number of people, 1 to 4, starting at 1. The buttons are disabled at the limits.
U5 [data-testid=total] shows price x people, formatted like 1,234원, always up to date.
U6 [data-testid=submit] is disabled until a time is chosen. After clicking it, [data-testid=done] shows a confirmation with the class, the time and the people. It is not visible before.
U7 All colours come from the CSS variables of the reference, defined once in :root with the same names and values. No other colour values anywhere.
U8 Only the font sizes of the reference, and spacing in steps of 4px.
U9 At 390px width: one column, page padding as in the reference, no horizontal scrolling, buttons at least 40px high.
U10 Clean code: no inline style attributes, no !important, no unused CSS classes, no inline event handlers, no duplicated blocks of code.
