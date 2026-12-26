# Coder-7B-Instruct

Coder-7B-Instruct is a 7B parameter code model tuned for agentic coding. It calls tools reliably and keeps to a JSON
schema when asked for structured output.

## Best practices

For the best results use sampling parameters temperature=0.2, top_p=0.95 and top_k=40, with a repetition penalty of 1.05.
Greedy decoding loops on long files.

## Limitations

It is not meant for long chains of reasoning or for maths proofs, and its prose is flat: do not use it to write text for
people.
