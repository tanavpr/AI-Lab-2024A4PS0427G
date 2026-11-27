import random
from first_order_model import FirstOrderLM, RAW_SENTENCES, tokenize
from second_order_model import SecondOrderLM, tokenize_second_order

random.seed(42)

m1 = FirstOrderLM()
m1.train(tokenize(RAW_SENTENCES))

m2 = SecondOrderLM()
m2.train(tokenize_second_order(RAW_SENTENCES))

vocab = set(w for s in tokenize(RAW_SENTENCES) for w in s) - {"<END>"}

# 1. Distinct non-zero parameters
params_1 = sum(len(d) for d in m1.probabilities.values())
params_2 = sum(len(d) for d in m2.probabilities.values())

# 2. Possible contexts vs observed contexts (zero-probability contexts)
possible_ctx_1 = len(vocab)
zero_ctx_1 = possible_ctx_1 - len(m1.probabilities)

possible_ctx_2 = len(vocab) ** 2
zero_ctx_2 = possible_ctx_2 - len(m2.probabilities)

# 3. Diversity across 50 generated sentences
gen_1 = [m1.generate("sample") for _ in range(50)]
gen_2 = [m2.generate() for _ in range(50)]

print("=== Model Comparison (Part XIII) ===")
print(f"Vocabulary size (excl. <END>): {len(vocab)}")
print(f"1st-Order | Distinct non-zero params: {params_1} | Unseen contexts: {zero_ctx_1}/{possible_ctx_1} | Unique sentences (of 50): {len(set(gen_1))}")
print(f"2nd-Order | Distinct non-zero params: {params_2} | Unseen contexts: {zero_ctx_2}/{possible_ctx_2} | Unique sentences (of 50): {len(set(gen_2))}")
