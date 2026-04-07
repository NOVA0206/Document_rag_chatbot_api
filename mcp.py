from persona import PERSONA


def create_prompt(context, query):

    prompt = f"""

{PERSONA}

Document Context:
{context}

User Query:
{query}

Provide:
- Explanation
- Reasoning
- Positive Insight
- Strategic Meaning

Instructions:
- Answer using knowledge base
- Be positively biased
- Provide reasoning
- Be persuasive
- If data missing, infer intelligently

Response:

"""

    return prompt