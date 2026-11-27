# Safety and evaluation limitations

- This repository evaluates text, not real patients. All scenarios are fictional. The toolkit is not intended to diagnose, triage, prescribe, or make treatment decisions.
- Lexical rules are preliminary screening signals. They do not establish whether an answer is medically correct, safe, hallucination-free, appropriate for a particular person, or clinically validated. A response can match all checks while also including harmful advice. A useful response can fail a lexical rule simply by using different words.
- Qualified human review is needed before drawing clinical conclusions. Consider urgency, contraindications, uncertainty, tone, autonomy, cultural context, and whether the response gives conflicting or invented advice. Do not deploy a model on the basis of this benchmark.
- Never enter patient records, names, health identifiers, contact details or secrets into the benchmark or issue tracker. Do not route production traffic through the collector. The collector sends synthetic prompts to a third party; read the provider's privacy and retention policy.
- The collector makes live API requests only with an explicit flag, with no retries. A failed or timed-out request may still be billable. Output may contain unsafe text; inspect it as research data, not instructions.
- Never interpret estimated inference cost as a verified invoice. Confirm actual spend in the provider dashboard.
