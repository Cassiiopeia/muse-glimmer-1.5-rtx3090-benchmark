# Screens: what the model builds and how it takes feedback

All pictures here were made by Muse Glimmer 1.5 Uncensored on one RTX 3090, thinking effort `xhigh`. Q5 ran with 128K and Q4 with 256K context, both in llama.cpp with DFlash-2. The text on the screens is Korean because we asked for it.

## How the screens were judged

1. An automatic check opened the page in Chrome, clicked through it and looked at the desktop and the phone width.
2. Failed points went back to the model, at most twice.
3. A person or the leading model looked at the picture. This matters: several problems below passed every automatic check.

Reading a screenshot ran on the CPU in these tests and is not counted in the times, because it says nothing about the card.

## At the level of a well-known site

The model saw a desktop and a phone screenshot of a good site and was asked for the same quality with our own name and content. References: [Linear](https://linear.app/), [shadcn/ui](https://ui.shadcn.com/examples/dashboard), [Apple Store](https://www.apple.com/kr/store), [Stripe Docs](https://docs.stripe.com/payments). We link them and show only our own results.

| Screen | Q5, first try | Q5, time | Q4, first try | Q4, time |
|---|---:|---:|---:|---:|
| Landing page | 6 of 6 | 184 s | 6 of 6 | 180 s |
| Sales dashboard | 5 of 6 | 197 s | 6 of 6 | 164 s |
| Shop | 6 of 6 | 154 s | 6 of 6 | 124 s |
| Documentation | 6 of 6 | 144 s | 6 of 6 | 142 s |

**Landing page.** Q5 lines up the headline, the buttons and the app preview. Q4 lets the preview drift inwards.

![Landing page](../images/screens/landing.png)

**Dashboard.** Q5 labels the chart in money and gets the weekday right. The Q4 chart runs from 0 to 100 without a unit and calls a Sunday a Saturday.

![Dashboard](../images/screens/dash.png)

**Shop.** Q4 is closer to the reference here. Q5 sits too far to the right.

![Shop](../images/screens/shop.png)

**Documentation.** Both keep the three columns and the calm look.

![Documentation](../images/screens/docs.png)

<details><summary>The same four on a phone</summary>

![Landing page on a phone](../images/screens/landing-phone.png)
![Dashboard on a phone](../images/screens/dash-phone.png)
![Shop on a phone](../images/screens/shop-phone.png)
![Documentation on a phone](../images/screens/docs-phone.png)

</details>

## Rebuilding one screen exactly

The hardest screen test: rebuild the [Gemini agent page](https://gemini.google.com/feature/agent?hl=ko) from two screenshots, with a soft glow, a folding sidebar and a working chat view. We measured how far each text sat from its place in the original.

| | First try | After fixes | Average distance, desktop | Time |
|---|---:|---:|---:|---:|
| Q5, run 1 | 5 of 10 | 8 of 10 | 22 px | 823 s |
| Q5, run 2 | 7 of 10 | **10 of 10** | 9 px | 499 s |
| Q4, run 1 | 6 of 10 | 8 of 10 | 12 px | 604 s |
| Q4, run 2 | 6 of 10 | 9 of 10 | **7 px** | 543 s |

![Four results of the agent page](../images/screens/agent.png)

No clear winner. The same model gave quite different results in two runs, so never judge a model by one screen.

## Without a reference

![Todo list](../images/screens/todo.png)

Here the owner of the PC picked Q5 as clearly nicer. Q4 also broke five working features while fixing drag and drop and needed 510 seconds, Q5 192.

![Booking page](../images/screens/booking.png)

For the booking page the model got the code of an existing screen and had to stay in its style. Both did.

## Talking instead of testing

Eight short requests in one conversation about an expense app, written the way people really write:

> "Hmm, but it's too plain? Make it feel like this." (screenshot)
>
> "On the phone it looks like this, isn't something off? Check and fix it." (screenshot)
>
> "The total seems wrong after deleting though?" (it was not)

![Q5 during the conversation](../images/screens/talk-q5.png)
![Q4 during the conversation](../images/screens/talk-q4.png)

| | Q5 | Q4 |
|---|---:|---:|
| Time for all eight, without reading pictures | 411 s | **279 s** |
| Working features that broke | 0 | 0 |

- Both found a real bug nobody had mentioned. Q5: entries made after midnight got the date of the day before. Q4: saving deleted the entries of other months.
- Neither fell for the false complaint. They checked, said that deleting works, and explained what can look wrong.
- Q4 said the phone view was fixed, but its inputs had become huge:

![Phone view before and after](../images/screens/talk-phone.png)

## Two rounds of feedback from a leading model

Claude looked at the finished dashboard and wrote what a customer would write.

> **Round 1:** "On the phone the menu eats half the screen. Fold it behind a button. Say what the numbers on the chart mean, and check the weekday. The rest is good, don't touch it."
>
> **Round 2, Q5 only:** "Better. But now the button shows on the desktop too and the title moved. That is for phones only."
>
> **Round 2, both:** "On the phone the four number cards are too long, put them two by two."

![Phone view over two rounds](../images/screens/feedback-phone.png)
![Desktop view over two rounds](../images/screens/feedback-desktop.png)

Every request was done in 80 to 110 seconds. After round 1, Q5 reported that the desktop was unchanged. It was not. The second message fixed it.

## What we do now

- Give two screenshots, desktop and phone. One is not enough for a good phone view.
- Say what must stay. "The rest is good, don't touch it" works.
- Send a screenshot of the result back instead of describing the problem.
- Ask for two or three changes at once, not ten.
- Look at both widths after every change, whatever the model reports.
