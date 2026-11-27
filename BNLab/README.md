# AI Laboratory: Bayesian Networks and Autoregressive Language Models

## Repository Structure

```text
bn-autoregressive-lm/
├── first_order_model.py   # First-order Markov LM P(X_t | X_{t-1}), normalization test, greedy vs sampling
├── second_order_model.py  # Second-order Markov LM P(X_t | X_{t-2}, X_{t-1}), normalization test, sampling
├── compare_models.py      # Part XIII quantitative comparison between 1st-order and 2nd-order models
├── outputs.txt            # Saved execution outputs, normalization tests, and generated sentences
└── README.md              # Conditional probability tables, answers to Questions 1-14, and LLM reflection
```

## How to Run

```bash
python first_order_model.py > outputs.txt
python second_order_model.py >> outputs.txt
python compare_models.py >> outputs.txt
```

---

## Conditional Probability Tables (Part IV & Question 3)

Dataset (6 sentences, lowercased with `<START>` and `<END>`):
- `<START> the cat sat on the mat <END>`
- `<START> the cat sat on the rug <END>`
- `<START> the dog sat on the mat <END>`
- `<START> the dog ran to the park <END>`
- `<START> the cat ran to the park <END>`
- `<START> the dog sat on the rug <END>`

| Current Word $w_i$ | Next Word $w_j$ | Count $C(w_i, w_j)$ | $P(w_j \mid w_i)$ |
| :--- | :--- | :---: | :---: |
| **the** (total = 12) | `cat` | 3 | $3/12 = 0.2500$ |
| | `dog` | 3 | $3/12 = 0.2500$ |
| | `mat` | 2 | $2/12 = 0.1667$ |
| | `rug` | 2 | $2/12 = 0.1667$ |
| | `park` | 2 | $2/12 = 0.1667$ |
| **cat** (total = 3) | `sat` | 2 | $2/3 = 0.6667$ |
| | `ran` | 1 | $1/3 = 0.3333$ |
| **dog** (total = 3) | `sat` | 2 | $2/3 = 0.6667$ |
| | `ran` | 1 | $1/3 = 0.3333$ |
| **sat** (total = 4) | `on` | 4 | $4/4 = 1.0000$ |
| **ran** (total = 2) | `to` | 2 | $2/2 = 1.0000$ |

**Zero-probability transitions (examples):** $P(\text{the} \mid \text{the}) = 0$, $P(\text{on} \mid \text{ran}) = 0$, $P(\text{to} \mid \text{sat}) = 0$, $P(\text{mat} \mid \text{cat}) = 0$. Any pair not observed consecutively in the corpus has probability $0$.

---

## Model Comparison (Part XIII)

| Metric | 1st-Order Model | 2nd-Order Model |
| :--- | :---: | :---: |
| Distinct non-zero parameters | 17 | 19 |
| Unseen (zero-probability) contexts | 0 / 11 | 106 / 121 |
| Unique sentences (out of 50 sampled) | 21 | 6 |
| Qualitative coherence | Low — produces fragments (`<START> the park <END>`) and loops (`the cat sat on the cat sat on the mat`) | High — all generated sentences are grammatically valid (`<START> the dog ran to the park <END>`) |

---

## Answers to Questions 1–14

### Question 1
The chain-rule decomposition breaks the intractable problem of assigning a probability to an entire sentence at once into a sequence of local next-word prediction steps. To generate text, we simply sample $X_1$, condition on it to sample $X_2$, condition on $(X_1, X_2)$ to sample $X_3$, and repeat left-to-right until `<END>`.

### Question 2
The first-order Markov assumption states that the current word is conditionally independent of all earlier words given the immediately preceding word:
$$P(X_t \mid X_1, X_2, \dots, X_{t-1}) = P(X_t \mid X_{t-1})$$

### Question 3
See the Conditional Probability Table above. Zero-probability transitions occur for every word pair $(w_i, w_j)$ that never appears consecutively in the training set (e.g., `sat -> to`, `ran -> on`, `cat -> mat`).

### Question 4
Transition counts are stored in `self.counts`, a nested dictionary (`defaultdict(lambda: defaultdict(int))`) inside `FirstOrderLM`, where `self.counts[curr_w][next_w]` holds $C(w_i, w_j)$.

### Question 5
$P(X_t \mid X_{t-1})$ is computed inside `FirstOrderLM.train()` by summing all outgoing counts for `curr_w` (`total = sum(next_dict.values())`) and dividing each transition count by `total`, storing the result in `self.probabilities[curr_w][next_w]`.

### Question 6
The program supports both:
- **Sampling (`sample_next`):** Draws a word randomly using `random.choices()` weighted by $P(w \mid w_{\text{prev}})$. Lower-probability words still have a chance of being selected.
- **Greedy (`predict_next_greedy`):** Deterministically picks $\arg\max_w P(w \mid w_{\text{prev}})$.

### Question 7
If a word has no observed outgoing transitions, `get_distribution(word)` returns an empty dictionary `{}`, `sample_next` / `predict_next_greedy` returns `None`, and `generate()` breaks out of the loop early instead of crashing with a `KeyError`.

### Question 8
If $\sum_v P(v \mid w) = 0.87 \neq 1.0$, the implementation violates a fundamental axiom of probability. It indicates a bug such as dividing by the wrong denominator (e.g., total corpus size instead of outgoing counts for $w$), dropping transitions (like `<END>`), or faulty smoothing/rounding.

### Question 9
No. For example, $\arg\max_w P(w \mid \text{the})$ ties between `cat` and `dog` ($0.25$), and in a first-order model, after `on the`, `the` can still predict `cat` or `dog` (producing *"<START> the cat sat on the cat sat on the mat <END>"*), which violates human grammatical expectations. A probability model only reflects statistical frequencies in its training data and context window, whereas humans use syntax, semantics, and world knowledge.

### Question 10
- **Greedy mode** produces zero variation: every run outputs the exact same looping sequence (`<START> the cat sat on the cat sat on...`) until `max_len` terminates it.
- **Sampling mode** produces high variation (e.g., `<START> the dog sat on the mat <END>`, `<START> the park <END>`, `<START> the cat ran to the rug <END>`) because each step draws probabilistically from the distribution.

### Question 11
1. **Graph structure:** Each node $X_t$ has two incoming edges ($X_{t-2} \to X_t$ and $X_{t-1} \to X_t$) instead of one.
2. **CPT:** Rows are indexed by word pairs $(X_{t-2}, X_{t-1})$ rather than single words, growing the table size from $O(|V|^2)$ to $O(|V|^3)$.
3. **Context:** Uses the previous two tokens instead of one, allowing the model to distinguish `(<START>, the)` from `(on, the)`.
4. **Data needed:** Requires significantly more training data because most word pairs never appear, causing data sparsity (106 of 121 possible contexts are unseen).

### Question 12
Increasing context lets the model disambiguate phrases (e.g., knowing `on the` is followed by `mat`/`rug`, not `cat`/`dog`), improving coherence. However, the number of possible contexts grows exponentially as $|V|^n$ (where $n$ is the context length). With limited data, almost all entries in the CPT have count 0, making probability estimates unreliable or undefined.

### Question 13
Approach B is preferable because:
- **Specifying intended behaviour** prevents the LLM from importing heavy libraries or building the wrong model.
- **Understanding the representation** ensures the developer knows what variables and dependencies are being encoded.
- **Validating the implementation** catches silent bugs (like missing `<END>` tokens or infinite greedy loops).
- **Testing probabilistic invariants** ($\sum P = 1$) mathematically verifies correctness rather than trusting code by sight.
- **Distinguishing implementation from model** clarifies that Python dictionaries are just one way to realize the underlying Bayesian network.

### Question 14
Thinking of the language model as a Bayesian network provided:
1. **A factorisation of the joint distribution:** Turning $P(X_1, \dots, X_T)$ into a product of local conditional distributions via the chain rule.
2. **A way to reason about independence assumptions:** Making explicit what information is discarded when moving from full history to 1st-order or 2nd-order Markov graphs.
3. **A way to test whether an implementation matches its specification:** Checking that every conditional distribution in the CPT sums to 1.0 and that sampling follows the topological order of the DAG.
4. **A way to understand the effect of increasing context:** Directly visualizing why adding parent nodes ($X_{t-2} \to X_t$) increases coherence at the cost of exponential CPT growth.

---

## Reflection on LLM Usage & Code Validation (Deliverable 7)

The LLM was prompted with a behavioural specification (data structures, exact probability formula, no ML libraries) rather than a vague request. During code inspection, two issues were caught and verified:
1. **Greedy infinite loop:** In the first-order model, `the` has `cat` as its argmax, and `on` leads back to `the`. Without a `max_len` safeguard in `generate()`, greedy decoding loops forever (`<START> the cat sat on the cat sat on...`). Adding `max_len=20` prevented an infinite loop.
2. **Second-order start boundary:** The initial second-order draft only prepended a single `<START>` token, which skipped predicting the first word from `(<START>, <START>)`. Prepending two `<START>` tokens fixed the boundary condition so generation starts cleanly from `(<START>, <START>)`.
