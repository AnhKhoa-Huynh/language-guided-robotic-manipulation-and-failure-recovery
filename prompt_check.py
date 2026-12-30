"""Exploratory prompt revision. Reuses the original evaluation examples."""

from goals import test, rules
from pathlib import Path
import json, sys, time


def chat(path):
    if not Path(path).exists():
        sys.exit("Supply a local GGUF")
    from llama_cpp import Llama, LlamaGrammar

    llm = Llama(
        model_path=path, n_ctx=512, n_threads=1, n_threads_batch=1, verbose=False
    )
    grammar = LlamaGrammar.from_string(
        'root ::= "north" | "south" | "unknown"', verbose=False
    )

    def infer(s):
        prompt = (
            "<|im_start|>system\nExtract the destination of the red cube. Answer north, south or unknown. If the two cubes do not have distinct assigned destinations answer unknown.<|im_end|>\n"
            f"<|im_start|>user\n{s}\nWhere does red go?<|im_end|>\n<|im_start|>assistant\n"
        )
        answer = llm(prompt, grammar=grammar, temperature=0, max_tokens=5)["choices"][
            0
        ]["text"].strip()
        return {"north": "A", "south": "B", "unknown": "C"}[answer]

    return infer


if __name__ == "__main__":
    model = chat(sys.argv[1])
    rows = []
    for s, label in test:
        t = time.perf_counter()
        pred = model(s)
        print(label, pred, flush=True)
        rows.append(
            dict(
                text=s,
                label=label,
                llm=pred,
                seconds=time.perf_counter() - t,
                rules=rules(s),
            )
        )
    Path("results/revised.json").write_text(json.dumps(rows, indent=2))
