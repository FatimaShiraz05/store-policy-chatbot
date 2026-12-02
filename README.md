# Store Policy Chatbot

**🔴 Live demo: [store-policy-chatbot.streamlit.app](https://store-policy-chatbot.streamlit.app)**

Answers customer questions about delivery, returns and payment **only from the shop's own policies**, and shows the source. If the policies do not cover a question, it says so and gives the contact address. Customers can ask in **English, Malay or Roman Urdu**.

![Chatbot](screenshots/chat.png)

## What it does for a business

- Answers the same questions ("How long is delivery to Sabah?") at any hour
- **Does not invent rules**: by default the answer is the exact text of the policy
- The shop changes one text file, [`policies.md`](policies.md), and the bot uses the new text

## How it works

1. Plain code compares the question with the keywords and text of each policy section.
2. If no section matches well enough, the answer is "I could not find this in our policies".
3. Otherwise the bot shows the policy text and the section name. A Roman Urdu question gets the Roman Urdu version of the policy with the English original below it. These versions are fixed text in `policies.md`, so nothing is translated while the bot answers. They were drafted with AI help, and a shop should check them before use. `evaluate.py` checks that both versions contain the same numbers.

## Test results

[`questions.csv`](questions.csv) has 72 questions. `python evaluate.py` gives:

| | Right section | Correctly said "I don't know" |
|---|---|---|
| 44 questions used while building | 34 of 34 | 10 of 10 |
| **28 test questions** | **16 of 20** | **7 of 8** |

In the 4 missed test questions the bot said "I don't know" instead of guessing. The one wrong answer was for "Do you deliver to Singapore?", where it showed the delivery times for Malaysia.

How honest is that number? When I first ran the 28 test questions, the result was 17 of 20 and 6 of 8, with more wrong answers. I then made the matching stricter because of mistakes in the building set. I had already seen the test results at that point, so they are not completely fresh.

## Should an AI write the answers?

I tested that too: `python evaluate.py --ai` lets a small local model (`gemma3:1b` with Ollama) rewrite the policy text. The code rejects an answer with a number that is not in the policy. **That was not enough.** Of the 14 AI answers that passed, at least 5 were wrong or not supported by the policy:

| Question | The AI said | The policy says |
|---|---|---|
| Can earrings be returned? | "Yes, you can return unused earrings" | Earrings cannot be returned |
| Pesanan saya belum sampai lagi | "Please allow 1 to 3 working days" | 2 to 3, or 5 to 7 working days |
| It has been a week and nothing has arrived yet | "We are investigating the status of your order" | Nothing like that |

So the AI mode is **off by default** and not part of the live demo. All its answers are in [`ai_results.json`](ai_results.json). A larger model would do better, but it needs the same kind of test first.

## Run it

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py                                  # chat at http://localhost:8501
python bot.py "Boleh saya pulangkan barang?"          # one question
python evaluate.py                                    # the test
```

## Limits

- Malay questions are understood, but answered in English. Malay answers need a Malay version of each policy, added in the same way as the Roman Urdu one.
- It knows policies only, not orders. "Where is my parcel?" gets the delivery times, not a tracking status.
- It matches words, not meaning, so unusual wording can end in "I don't know".
- The shop and its policies are fictional.

**Tech:** Python · Streamlit · Ollama (optional)
