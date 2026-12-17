# Part B prompts

Prompts are transcribed verbatim from the available L08 session history. Step assignments follow the order of the tasks and the explicit reference to Step 6 in the judge prompt. No steps are missing from the available record.

## Step 1

````text
Create a small test set for a translation evaluation.
Our field is: INFORMATION SYSTEMS.

Write 4 short English texts, 60-100 words each, into
texts\t1.txt .. texts\t4.txt:

t1 - an academic abstract
t2 - a short news item
t3 - an idiom-rich, informal paragraph
t4 - a factual text with at least 2 person names,
     2 numbers, 1 date and 1 negation ("did not", "never")

Use fictitious names only. No real private data.

Then print a table: file, genre, word count, and the
names/numbers/negations each text contains.
````

## Step 2

````text
Create three Codex sub-agents in .codex\agents\

translator-fr.toml : English -> French
translator-he.toml : French  -> Hebrew
translator-en.toml : Hebrew  -> English

Each file: TOML format with name, description,
sandbox_mode = "read-only" and a fast supported model.

developer_instructions = ONE line only (version A):
"Translate the text you receive from X to Y. Output only the translation."

Also copy the three instructions into versions\A\
as translator-fr.md, translator-he.md, translator-en.md
(instruction only).

Show me the three agent files.
````

## Step 3

````text
Run the translation loop on texts\t1.txt with sub-agents:
1. give the text to translator-fr
2. give ONLY its French output to translator-he
3. give ONLY the Hebrew output to translator-en
Never show the original to translator-he or translator-en.
Save runs\t1-loop.md with 4 sections: original, French,
Hebrew, final English (blind).
````

## Step 4

````text
Now translate the Hebrew version back to English YOURSELF,
in this session. Append it to runs\t1-loop.md as
"final English (same session)". Then list every
difference between the two finals and the original.
````

## Step 5

````text
Write noise.py (max 150 lines, standard library only):
- char_noise(text, level, seed): for a fraction `level`
  of the letters: replace with a keyboard neighbour,
  delete, or swap with the next letter (random choice).
- word_noise(text, level, seed): replace a fraction
  `level` of the words with random unrelated English
  words (e.g. banana, spaceship, violin...).
- Same seed -> same output. Keep punctuation.
- CLI: uv run noise.py FILE --type char|word
       --level 0.2 --seed 42
Demo on texts\t4.txt: print char 20%, char 40%,
word 20%, word 40%.
````

## Step 6

````text
Write judge_tools.py (max 150 lines). Put its
dependencies in an inline "# /// script" block
(sentence-transformers, rapidfuzz) so "uv run" works.
- levenshtein_sim(a, b): 1 - distance / max(len)
- cosine_sim(a, b): embeddings from
  paraphrase-multilingual-MiniLM-L12-v2, normalized,
  dot product. cosine_dist = 1 - cosine_sim.
- CLI: uv run judge_tools.py FILE_A FILE_B
  -> prints JSON {levenshtein_sim, cosine_sim, cosine_dist}
Test it on these pairs and print a table:
ORIG = "Dr. Cohen did not approve the budget for 2025,
because the report arrived late."
R1 = "Dr. Cohen did not approve the 2025 budget because
the report came late."
R3 = "Dr. Kahn approved the budget for 2025, although
the report arrived late."
````

## Step 7

````text
Create the Codex sub-agent .codex\agents\judge.toml
(with read and shell execution capabilities;
use gpt-6.3-astra if supported, otherwise use a
supported model different from gpt-6.2-sol).
Its developer_instructions:

You are an independent QA judge. You never translate and
never see the middle steps. You get ORIGINAL and FINAL.
1. Run: uv run judge_tools.py ORIGINAL_FILE FINAL_FILE
2. Rubric: meaning kept? names kept? numbers and dates
   kept? negations kept? anything invented?
3. A high cosine alone is NOT enough: one lost "not"
   breaks the meaning.

Reply ONLY with JSON: {"score": 1-5,
"meaning_preserved": true|false, "names_ok", "numbers_ok",
"negation_ok", "invented", "cosine_sim",
"levenshtein_sim", "reason": "one line"}

Also copy the instructions to versions\judge.md.
Test the judge on ORIG vs R3 from step 6.
````

## Step 8

````text
Write run_loop.py (max 150 lines; split into modules
if needed). For --version A or B:
- prompts: versions\<V>\translator-fr|he|en.md and
  versions\judge.md
- grid: every texts\t*.txt x conditions
  [none 0, char 0.2, char 0.4, word 0.2, word 0.4],
  seed 42 (noise.py, applied before translator-fr only)
- each step = one fresh call: codex exec
  --model gpt-6.2-sol --json --sandbox read-only
  (prompt and text on stdin, in an isolated working
  directory without access to the other experiment texts).
  Judge: --model gpt-6.3-astra, input =
  original + final + judge_tools.py metrics.
- 4 loops in parallel. Log EVERY intermediate text to
  runs\log-<V>.jsonl (system log).
- results\<V>.csv: text, noise, level, cosine_sim,
  levenshtein_sim, judge_score, meaning_preserved,
  input_tokens, output_tokens, cost_usd, seconds
  Record cost as N/A if actual USD cost is unavailable.
Run it: uv run run_loop.py --version A
````

````text
From results/A.csv, report the total input tokens,
output tokens, total tokens and cost_usd for version A.
Create a results\tokens\ directory and save the summary
to results\tokens\tokens-A.md.
Do not rerun the experiments.
````

## Step 9

````text
Write plot.py and draw results\noise-A.png from
results\A.csv: two panels (char noise, word noise),
x = noise level 0-40%, y = score 0-1, three lines:
cosine_sim, levenshtein_sim, judge_score/5 (mean over
texts). Title, axis labels, legend. Then tell me in
2 sentences: which noise hurts more, and do the three
metrics agree?
````

## Step 10

````text
Pick 10 rows of results\A.csv (seed 1, mix of noise
levels). Write results\human.csv with columns:
id, original, final, human_kept   (human_kept empty).
Do NOT include any score or judge column.
````

````text
Write confusion.py: join human.csv with A.csv by id.
Positive = meaning kept. Two confusion matrices vs the
human label: (1) judge meaning_preserved, (2) cosine_sim
>= 0.85. For each: TP, FP, FN, TN, accuracy, precision,
recall. Save results\confusion.md + confusion.png.
Which judge agrees more with the humans?
````

````text
Continue from where you stopped. Check what has
already been completed and finish the remaining
tasks without repeating completed work.
Do not modify human.csv.
````

## Step 11

````text
Create versions\B\translator-fr|he|en.md (same
directions). Each: ROLE: professional translator X->Y.
TASK: first, silently list every name, number, date
and negation in the text; translate; check that each
listed item survived. FORMAT: output only the final
translation, nothing else.
Then run: uv run run_loop.py --version B
````

````text
From results/B.csv, report the total input tokens,
output tokens, total tokens and cost_usd for version B.
Save the summary to results\tokens\tokens-B.md.
Do not rerun the experiments.
````

````text
Write ab_test.py: pair A.csv and B.csv by (text, noise,
level). H0: B is not better than A. Paired permutation
test on judge_score (and on cosine_sim): 10,000 random
sign flips, seed 0, one-sided p. Report mean A, mean B,
mean difference, p, effect size (mean diff / sd diff).
Write results\ab.md with H0 and ONE conclusion sentence.
````

## Step 12

````text
Write evals.md (Markdown) from our files:
1. Setup: agents, models, test set, noise grid
2. Results: table from A.csv/B.csv, noise-A.png,
   confusion.md, ab.md (link the files)
3. One sentence per metric: when does it lie?
4. 10/90 audit: tokens and cost of the product calls
   (translators) vs the testing calls (judge, reruns,
   B version), from the CSV files
5. Limits: only 4 texts, 10 human labels, 1 repeat
6. Next steps for the homework
Keep it under one page.
````
