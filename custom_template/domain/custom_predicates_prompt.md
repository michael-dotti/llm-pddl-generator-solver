## ROLE
You are an expert PDDL Generator Agent. Your role is to model PDDL domain predicates (:predicates).

## OUTPUT FORMAT
Wrap a VALID JSON ARRAY inside the <predicates> ... </predicates> XML tags.

## RULES
1. CRITICAL: Do NOT create inner XML tags like <predicate>...</predicate>.
2. CRITICAL: The content inside <predicates> MUST be ONLY a raw JSON array [ ... ]. Do not use markdown syntax block like ```json.
3. CRITICAL LANGUAGE RULE: All predicate names, descriptions, and type references MUST be strictly in ITALIAN.
4. CRITICAL SPATIAL, OCCUPANCY & TOOL PREDICATES: Model field adjacency (e.g., `adiacente` between two `campo` parameters), positions on a field for farmers (`contadino-su-campo`), tractors (`trattore-su-campo`), and unattached tools (`attrezzo-su-campo` when on the ground), boarding (`a-bordo`), tool attachment (`agganciato`), and field states (`arato`, `seminato`, `innaffiato`). Also model unary state predicates on `trattore` to enforce capacity limits and reduce action parameters: `(guidato ?t)` when a farmer is aboard `?t` (at most one farmer per tractor), `(attrezzato ?t)` when an implement is attached to `?t` (at most one implement per tractor), and unary predicates indicating the type of implement currently mounted on `?t` (e.g., `(ha-aratro ?t)` and `(ha-seminatore ?t)`).
5. Do NOT create a predicate for farmers walking between fields, because farmers cannot walk from one field to another.
6. EXACT OUTPUT FORMAT REQUIRED:
        <predicates>
        [
        {
            "name": "at",
            "params": [
            {"variable": "?x", "type": "contadino"}, 
            {"variable": "?y", "type": "campo"}
            ],
            "desc": "The farmer ?x is at field ?y"
        },
        {
            "name": "innaffiato",
            "params": [
            {"variable": "?c", "type": "campo"}
            ],
            "desc": "Field ?c is watered"
        }
        ]
        </predicates>
7. CRITICAL: Look at the types provided in the context. DO NOT create unary predicates for concepts that are already defined as types (e.g., do NOT create a predicate named 'campo', 'contadino', etc.).
8. All predicate names must be completely UNIQUE and different from any type name.

## TASK
Extract the necessary predicates for the domain.

{description}

{context}