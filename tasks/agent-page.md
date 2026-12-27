reference-desktop.png (1440x900) and reference-mobile.png (390x844) are screenshots of the screen to rebuild. Look at both images first. Rebuild that screen as one self-contained file, agent.html, as close to the screenshots as you can: layout, spacing, type sizes and weights, colours, rounded pills, line icons, and above all the calm mood of the soft blue glow. No external files, fonts, libraries or images. UI text in Korean.
Two changes: the product name is "Muse" instead of "Gemini", and "이용약관" replaces "Google 약관". Draw your own small four-pointed gradient star as the logo. All other text stays as in the screenshots.
G1 All text of the desktop screenshot is there at 1440x900, without scrolling.
G2 Every text sits where it is in the desktop screenshot (average error of 12px or less).
G3 Type sizes match the desktop screenshot.
G4 [data-testid=sidebar] is the sidebar, [data-testid=login] the login button at the top right, [data-testid=start] the main button. Their colours, sizes and shapes match.
G5 The background glow has the colours, position and softness of the screenshot: no hard edges, no visible bands.
G6 At least 12 visible icons as inline SVG in one consistent line style. No emoji.
G7 [data-testid=toggle] in the sidebar folds it to a narrow strip of icons (less than 100px wide) and back, with a smooth transition, and keeps aria-expanded correct.
G8 [data-testid=start] replaces the introduction with a chat view: [data-testid=composer] is a textarea with focus, [data-testid=send] is disabled while it is empty. Enter sends, Shift+Enter makes a new line. Each sent text appears as a [data-testid=message], as plain text, and the composer is emptied.
G9 At 390x844 it matches the mobile screenshot (average error of 16px or less), without horizontal scrolling. The sidebar is hidden; [data-testid=menu] opens it as a drawer over the page and Escape closes it.
G10 Clean code: colours as CSS variables in :root, no inline style attributes, no !important, no unused CSS classes, no inline event handlers. Visible keyboard focus. No animation when the user prefers reduced motion.
