import random
from collections import defaultdict
from first_order_model import RAW_SENTENCES


def tokenize_second_order(sentences):
    # Two <START> tokens so the first word can be conditioned on (<START>, <START>)
    return [["<START>", "<START>"] + s.lower().split() + ["<END>"] for s in sentences]


class SecondOrderLM:
    def __init__(self):
        self.counts = defaultdict(lambda: defaultdict(int))
        self.probabilities = {}

    def train(self, tokenized_sentences):
        for sentence in tokenized_sentences:
            for i in range(len(sentence) - 2):
                context = (sentence[i], sentence[i + 1])
                next_w = sentence[i + 2]
                self.counts[context][next_w] += 1

        for context, next_dict in self.counts.items():
            total = sum(next_dict.values())
            self.probabilities[context] = {
                next_w: count / total for next_w, count in next_dict.items()
            }

    def get_distribution(self, w1, w2):
        return self.probabilities.get((w1, w2), {})

    def sample_next(self, w1, w2):
        dist = self.get_distribution(w1, w2)
        if not dist:
            return None
        words = list(dist.keys())
        probs = list(dist.values())
        return random.choices(words, weights=probs, k=1)[0]

    def generate(self, max_len=20):
        sentence = ["<START>", "<START>"]
        for _ in range(max_len):
            nxt = self.sample_next(sentence[-2], sentence[-1])
            if nxt is None:
                break
            sentence.append(nxt)
            if nxt == "<END>":
                break
        return " ".join(sentence[1:])  # display single <START>

    def test_normalization(self):
        print("=== Probability Normalization Test (2nd Order) ===")
        all_passed = True
        for ctx, dist in self.probabilities.items():
            total = sum(dist.values())
            status = "PASS" if abs(total - 1.0) < 1e-9 else "FAIL"
            if status == "FAIL":
                all_passed = False
            print(f"{str(ctx):24s} -> sum = {total:.6f} [{status}]")
        print(f"Overall: {'ALL PASSED' if all_passed else 'FAILED'}\n")


if __name__ == "__main__":
    random.seed(42)
    data = tokenize_second_order(RAW_SENTENCES)
    model = SecondOrderLM()
    model.train(data)

    model.test_normalization()

    print("=== Sampled Sentences (2nd Order) ===")
    for i in range(1, 11):
        print(f"{i:2d}. {model.generate()}")
