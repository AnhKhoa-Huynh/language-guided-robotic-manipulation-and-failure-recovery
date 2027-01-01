import sys, json, re, time
from pathlib import Path

examples = [
    ("Put red north and blue south.", "A"),
    ("Send blue north and red south.", "B"),
    ("Sort the blocks.", "C"),
]
test = [
    ("Move the red cube north, then the blue one south.", "A"),
    ("Blue goes south. Red goes north.", "A"),
    ("North gets red and south gets blue.", "A"),
    ("Place blue on the southern pad and red on the northern pad.", "A"),
    ("Carry red south and blue north.", "B"),
    ("Put blue on the north target and red on the south target.", "B"),
    ("South for red, north for blue.", "B"),
    ("Blue belongs up north, red down south.", "B"),
    ("Put a cube on the north pad.", "C"),
    ("Sort red and blue.", "C"),
    ("Take them to the pads.", "C"),
    ("Put red and blue on the north pad.", "C"),
]


def rules(s):
    if re.search(r"\b(no|never|not|avoid|except|don.t|instead|either|or)\b", s.lower()):
        return "C"
    # Match complete allocation terms, not substrings of unrelated words.
    tokens = re.findall(r"\b[a-z]+(?:[-'][a-z]+)*\b", s.lower())
    if {"east", "west", "eastern", "western"} & set(tokens):
        return "C"
    directions = {"northern": "north", "southern": "south"}
    words = [
        directions.get(word, word)
        for word in tokens
        if word in {"red", "blue", "north", "south", "northern", "southern"}
    ]
    if len(words) != 4 or len(set(words)) != 4:
        return "C"
    pair = set(words[:2])
    if pair in [{"red", "north"}, {"blue", "south"}]:
        return "A"
    if pair in [{"red", "south"}, {"blue", "north"}]:
        return "B"
    return "C"


def local(path):
    if not Path(path).is_file():
        sys.exit(
            "Missing GGUF. Supply a local Qwen model or run the explicit rules baseline."
        )
    from llama_cpp import Llama, LlamaGrammar

    llm = Llama(model_path=path, n_ctx=512, n_threads=3, verbose=False)
    grammar = LlamaGrammar.from_string('root ::= "A" | "B" | "C"', verbose=False)

    def infer(s):
        prompt = (
            "Classify the command. A means red north and blue south. B means red south and blue north. C means incomplete or conflicting. Answer one letter.\n"
            + "".join(f"{q} Answer: {a}\n" for q, a in examples)
            + s
            + " Answer: "
        )
        return llm(prompt, max_tokens=1, grammar=grammar, temperature=0)["choices"][0][
            "text"
        ].strip()

    return infer


if __name__ == "__main__":
    infer = local(sys.argv[1])
    rows = []
    for s, label in test:
        start = time.perf_counter()
        pred = infer(s)
        rows.append(
            dict(
                text=s,
                label=label,
                llm=pred,
                seconds=time.perf_counter() - start,
                rules=rules(s),
            )
        )
    Path("results/language.json").write_text(json.dumps(rows, indent=2))
