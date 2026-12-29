# WhatsApp Order Triage Showcase

Small shops in Pakistan often take orders in chat. One customer writes "2 black kurti medium size chahiye", the next says "payment kar di hai", and a third is upset because the suit arrived torn. They all land in the same list, and the person running the shop has to read every one to find out what matters first.

This is a small demo of how that list could be sorted. It takes messages like those, puts each one into a clear pile, picks out the useful details, and suggests a reply. A person reads the reply, edits it if needed, and approves it. The demo never sends anything.

The shop is called Gulmohar Store and it does not exist. All the messages, names, prices, order numbers and phone numbers are made up.

![The order queue on the left and one message open on the right](docs/screenshot.png)

## Try it

You need Python 3.10 or newer. There is nothing else to install.

Open a terminal in this folder and run:

```
python3 run.py
```

Then open http://127.0.0.1:8000 in your browser. On Windows the command may be `python run.py`. If that port is busy, choose another one, for example `python3 run.py 8001`.

You will see 24 sample messages in a mix of English and Roman Urdu. Click any of them, or press **Paste messages** and write your own. Please use made up messages there too.

## What you see for each message

1. **A category.** New order, payment, delivery question, change or cancel, complaint, product question, or needs a human.
2. **A priority with a reason.** A furious customer comes before someone asking about colours.
3. **A confidence score.** It shows how strongly the message matched the rules. It is not a measured chance of being right.
4. **The details it found.** Items, quantity, size, colour, name, phone, address, city, order number, amount, payment method and any hint of urgency.
5. **What is still missing.** For example, an order with no size and no address.
6. **A suggested reply.** It is written in English or Roman Urdu to match the customer. The copy button stays locked until you approve the text, and if you edit it afterwards you have to approve it again.

If a message is in the wrong pile, you can move it yourself and get a new draft.

## How it decides

There is no AI model here, only rules you can read. Each category has a list of phrases with a weight, and the highest total wins. If the total is weak, the message goes to a person instead of being forced into a pile. Voice notes, photos, Urdu script, very large orders and anything about legal action or an injury also go straight to a person.

Roman Urdu needs some care. In "do kurti", the word "do" means two. In "bhej do", it is part of "send it". A "3 piece suit" is one suit, and "khussa 38" is a shoe size. All of these have their own tests.

The replies are careful too. They never say that a payment arrived, that something is in stock, or that a refund is agreed, because the demo cannot know that.

## How well it works

The rules match the label on all 24 sample messages. That says little, because the rules were written with those messages in view.

So there is a second set of 20 messages, written after the rules. On the first run, 13 of the 20 were right. Five of the misses went to a person, and two went into the wrong pile. After fixing some of those mistakes, the score is 17 of 20 and the last three go to a person. Since the fixes were made after seeing the answers, 13 is the more honest number. Both sets are small and made up, so please do not read either score as real world accuracy.

You can print the current results with:

```
python3 evaluate.py
```

## Run the tests

```
python3 run_tests.py
```

They cover a clear order, a payment message, a complaint, an incomplete order, unclear messages that should go to a person, the quantity traps above, and the local server.

## What it does not do

* It does not connect to WhatsApp. You paste text in, or use the samples.
* It does not send replies, automatically or otherwise. A person must review every reply before any customer is contacted.
* It does not check payments, stock, couriers or real orders. A payment message is only what the customer says.
* It reads one message at a time, so it does not know what the same customer said earlier.
* It only knows the phrases and the six products it was given. Unusual spellings, sarcasm and long mixed messages can fool it.
* It cannot read Urdu script, voice notes or images.
* It keeps everything in memory. When you stop it, your changes are gone.
* It has no login and runs only on your own computer. It is a showcase, not something to run a shop on.

## Where things are

* `triage` holds the rules, the detail finder and the reply drafts.
* `data` holds the invented catalogue and both sets of messages.
* `web` holds the page you see in the browser.
* `tests` holds the tests.
* `run.py` starts the demo.
