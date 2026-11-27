import random
from collections import defaultdict

RAW_SENTENCES = [
    "the cat sat on the mat",
    "the cat sat on the rug",
    "the dog sat on the mat",
    "the dog ran to the park",
    "the cat ran to the park",
    "the dog sat on the rug",
]


def tokenize(sentences):
    return [["<START>"] + s.lower().split() + ["<END>"] for s in sentences]


class FirstOrderLM:
    def __init__(self):
        self.counts = defaultdict(lambda: defaultdict(int))
        self.probabilities = {}

    def train(self, tokenized_sentences):
        for sentence in tokenized_sentences:
            for i in range(len(sentence) - 1):
                curr_w, next_w = sentence[i], sentence[i + 1]
                self.counts[curr_w][next_w] += 1

        for curr_w, next_dict in self.counts.items():
            total = sum(next_dict.values())
            self.probabilities[curr_w] = {
                next_w: count / total for next_w, count in next_dict.items()
            }

    def get_distribution(self, word):
        return self.probabilities.get(word, {})

    def predict_next_greedy(self, word):
        dist = self.get_distribution(word)
        if not dist:
            return None
        return max(dist.items(), key=lambda x: x[1])[0]

    def sample_next(self, word):
        dist = self.get_distribution(word)
        if not dist:
            return None
        words = list(dist.keys())
        probs = list(dist.values())
        return random.choices(words, weights=probs, k=1)[0]

    def generate(self, mode="sample", max_len=20):
        sentence = ["<START>"]
        for _ in range(max_len):
            curr = sentence[-1]
            nxt = (
                self.predict_next_greedy(curr)
                if mode == "greedy"
                else self.sample_next(curr)
            )
            if nxt is None:
                break
            sentence.append(nxt)
            if nxt == "<END>":
                break
        return " ".join(sentence)

    def test_normalization(self):
        print("=== Probability Normalization Test (1st Order) ===")
        all_passed = True
        for word, dist in self.probabilities.items():
            total = sum(dist.values())
            status = "PASS" if abs(total - 1.0) < 1e-9 else "FAIL"
            if status == "FAIL":
                all_passed = False
            print(f"{word:10s} -> sum = {total:.6f} [{status}]")
        print(f"Overall: {'ALL PASSED' if all_passed else 'FAILED'}\n")


if __name__ == "__main__":
    random.seed(42)
    data = tokenize(RAW_SENTENCES)
    model = FirstOrderLM()
    model.train(data)

    # 1. Normalization Test (Part VII)
    model.test_normalization()

    # 2. CPT & Most Probable Next Word (Parts IV & VIII)
    print("=== Conditional Probability Tables & Greedy Predictions ===")
    for w in ["the", "cat", "dog", "sat", "ran"]:
        dist = model.get_distribution(w)
        best = model.predict_next_greedy(w)
        formatted = ", ".join(f"{k}: {v:.4f}" for k, v in dist.items())
        print(f"P(next | '{w}') = {{ {formatted} }}  | argmax = '{best}'")

    # 3. Generate 20 Sentences via Sampling (Part IX)
    print("\n=== 20 Sampled Sentences (Part IX) ===")
    for i in range(1, 21):
        print(f"{i:2d}. {model.generate(mode='sample')}")

    # 4. Greedy vs Sampling Comparison (Part X)
    print("\n=== Mode A: Greedy Generation (5 Sentences) ===")
    for i in range(1, 6):
        print(f"{i}. {model.generate(mode='greedy')}")

    print("\n=== Mode B: Sampling Generation (5 Sentences) ===")
    for i in range(1, 6):
        print(f"{i}. {model.generate(mode='sample')}")
