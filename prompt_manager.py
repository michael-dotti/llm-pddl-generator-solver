from pathlib import Path
from l2p import PromptBuilder # per aiutare LLM nel comprendere come eseguire correttamente il suo compito
from l2p.utils.pddl_prompt import load_custom_template, load_default_template # per caricare i template custom o quelli di default di l2p (legati a PromptBuilder)


def get_domain_prompts(selected_folder: str, current_domain_file_name: str):
    """
    In base alla cartella e al file selezionato, restituisce i 4 template necessari per generare domain.pddl:
    1. types
    2. predicates
    3. actions
    4. revise
    
    Se il dominio è 'farm', usa i prompt custom dettagliati.
    Altrimenti, carica i template di default di l2p.
    """
    
    # Verifico se il dominio attuale corrispone a "farm"
    is_farm = (
            (selected_folder or "").lower() == "farm"
            or (current_domain_file_name or "").lower().startswith("farm")
        )

    # 1. CASO DOMINIO FARM (Prompt Custom)
    if is_farm:

        # Mi assicuro che la cartella custom_template esista
        Path("custom_template/domain").mkdir(parents=True, exist_ok=True)

        print(f"\n[INFO] Caricamento prompt personalizzati per il dominio '{selected_folder}'...")

        # ------------------
        # TIPI
        # ------------------
        # 1. Configurazione base (ruolo, formato e regole generali)
        prompt_types = (
            PromptBuilder()
            .set_role("You are an expert PDDL Generator Agent. Your role is to model PDDL domain types (:types).")
            .set_format("Wrap a VALID JSON ARRAY inside the <types> ... </types> XML tags.")
            .add_rule("CRITICAL LANGUAGE RULE: All type names MUST be written strictly in ITALIAN")
            .add_rule("CRITICAL: Do NOT create inner XML tags like <type>...</type>.")
            .add_rule("CRITICAL: The content inside <types> MUST be ONLY a raw JSON array [ ... ].")
        )

        # 2. Regola opzionale/condizionale: compatibilità con il file di problema 
        # (attivata solo se il dominio in uso include frammenti di problem.pddl)
        if current_domain_file_name == "farm_v1" :
            prompt_types = prompt_types.add_rule("The type name must match the problem file objects")

        # 3. Specifiche di output, vincoli semantici strutturali e task finale
        # Inseriti qui i vincoli più importanti per evitare il "Bias di recenza"
        prompt_types = (prompt_types.add_rule("CRITICAL PDDL RULE: Do NOT include 'object' as a type. 'object' is a reserved PDDL keyword and is implicit. Start your hierarchy directly from user types (parent: 'object').")
            .add_rule("""EXACT OUTPUT FORMAT REQUIRED:
                <types>
                [
                    {"name": "contadino", "parent": "object"},
                    {"name": "campo", "parent": "object"}
                ]
                </types>""")
            .add_rule("Do NOT reuse type names as predicate names.")
            .set_task("Please process the domain description provided."))

        # carico il template personalizzato per i tipi
        prompt_types.save_prompt(filename="custom_template/domain/custom_types_prompt.md")
        custom_prompt_prompt = load_custom_template(filepath="custom_template/domain/custom_types_prompt.md")


        # ------------------
        # PREDICATI
        # ------------------
        # 1. Configurazione base
        prompt_predicates = (
            PromptBuilder()
            .set_role("You are an expert PDDL Generator Agent. Your role is to model PDDL domain predicates (:predicates).")
            .set_format("Wrap a VALID JSON ARRAY inside the <predicates> ... </predicates> XML tags.")
            .add_rule("CRITICAL: Do NOT create inner XML tags like <predicate>...</predicate>.")
            .add_rule("CRITICAL: The content inside <predicates> MUST be ONLY a raw JSON array [ ... ]. Do not use markdown syntax block like ```json.")
            .add_rule("CRITICAL LANGUAGE RULE: All predicate names, descriptions, and type references MUST be strictly in ITALIAN.")
            .add_rule(
                "CRITICAL SPATIAL, OCCUPANCY & TOOL PREDICATES: Model field adjacency (e.g., `adiacente` between two `campo` parameters), "
                "positions on a field for farmers (`contadino-su-campo`), tractors (`trattore-su-campo`), and unattached tools (`attrezzo-su-campo` when on the ground), "
                "boarding (`a-bordo`), tool attachment (`agganciato`), and field states (`arato`, `seminato`, `innaffiato`). "
                "Also model unary state predicates on `trattore` to enforce capacity limits and reduce action parameters: "
                "`(guidato ?t)` when a farmer is aboard `?t` (at most one farmer per tractor), "
                "`(attrezzato ?t)` when an implement is attached to `?t` (at most one implement per tractor), "
                "and unary predicates indicating the type of implement currently mounted on `?t` (e.g., `(ha-aratro ?t)` and `(ha-seminatore ?t)`)."
            )
            .add_rule("Do NOT create a predicate for farmers walking between fields, because farmers cannot walk from one field to another.")
        )

        # 2. Regola opzionale/condizionale: compatibilità con il file di problema 
        if current_domain_file_name == "farm_v1" :
            prompt_predicates = prompt_predicates.add_rule(
                "CRITICAL COMPATIBILITY RULE: Carefully read the Problem file snippet included in the description. "
                "Ensure your predicates match the entities and initial states provided (e.g., how tools or tractor types are defined)."
            )

        # 3. Specifiche di output, vincoli semantici strutturali e task finale
        prompt_predicates = ( prompt_predicates.add_rule("""EXACT OUTPUT FORMAT REQUIRED:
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
        </predicates>""")
            .add_rule("CRITICAL: Look at the types provided in the context. DO NOT create unary predicates for concepts that are already defined as types (e.g., do NOT create a predicate named 'campo', 'contadino', etc.).")
            .add_rule("All predicate names must be completely UNIQUE and different from any type name.")
            .set_task("Extract the necessary predicates for the domain.")
        )

        prompt_predicates.save_prompt(filename="custom_template/domain/custom_predicates_prompt.md")
        custom_predicates_prompt = load_custom_template(filepath="custom_template/domain/custom_predicates_prompt.md")

        # ------------------
        # AZIONI
        # ------------------
        # 1. Configurazione base
        prompt_actions = (
            PromptBuilder()
            .set_role("You are an expert PDDL Generator Agent. Your role is to model PDDL domain actions (:actions).")
            .set_format("Wrap a VALID JSON ARRAY inside the <actions> ... </actions> XML tags.")
            .add_rule("CRITICAL: The content inside <actions> MUST be ONLY a raw JSON array [ ... ] containing action objects, NOT raw PDDL code.")
            .add_rule("CRITICAL LANGUAGE RULE: All action names, parameters, descriptions, and type constraints MUST be in ITALIAN.")
            .add_rule("CRITICAL NAMING RULE: Action names must be clean, grammatically correct Italian verbs/phrases. Do NOT create distorted words.")
            .add_rule(
                "CRITICAL PARAMETER MINIMALITY & STATE PREDICATE RULE: Actions can have up to 4 parameters when strictly needed, "
                "but you MUST minimize the number of parameters in every action by leveraging unary state predicates `(guidato ?t)`, `(attrezzato ?t)`, "
                "and mounted-implement predicates (`(ha-aratro ?t)`, `(ha-seminatore ?t)`). "
                "Specifically: `sposta-trattore` should use 3 parameters (`?c1`, `?c2`, `?t`) by checking `(guidato ?t)` instead of passing the farmer; "
                "`arare-campo` and `seminare-campo` should use only 2 parameters (`?f`, `?t`) by checking `(guidato ?t)` and `(ha-aratro ?t)` / `(ha-seminatore ?t)` instead of passing the farmer or tool."
            )
            .add_rule("CRITICAL ADJACENCY & NO WALKING RULE: A tractor can move between two fields ONLY if they are adjacent (`adiacente`). Do NOT create any action that allows a farmer to walk or move between fields on foot; a farmer can only board/alight a tractor and move implicitly when the tractor moves.")
            .add_rule(
                "CRITICAL BOARDING & DRIVING RULE: When boarding a tractor (`salire-sul-trattore`), require `(not (guidato ?t))` and `(not (a-bordo ?c ?t))`, and add BOTH `(guidato ?t)` and `(a-bordo ?c ?t)` while removing `(contadino-su-campo ?c ?f)`. "
                "When alighting (`scendere-dal-trattore`), require `(a-bordo ?c ?t)`, `(guidato ?t)`, and `(trattore-su-campo ?t ?f)`, add `(contadino-su-campo ?c ?f)`, and delete BOTH `(guidato ?t)` and `(not (a-bordo ?c ?t))` (i.e. put `(a-bordo ?c ?t)` in `effects.delete` and `(not (a-bordo ?c ?t))` is not needed as a positive add, just delete `(a-bordo ?c ?t)` and `(guidato ?t)`). "
                "A tractor CANNOT move on its own (`sposta-trattore`): it requires `(guidato ?t)` and `(adiacente ?c1 ?c2)`. "
                "Only update the tractor's field position; the farmer (`a-bordo`) and any attached tool (`agganciato`) remain attached/aboard and move implicitly with the tractor."
            )
            .add_rule(
                "CRITICAL SINGLE-TOOL ATTACH / DETACH RULE: To attach (`aggancia-attrezzo`) or detach (`sgancia-attrezzo`) a tool (aratro or seminatore), "
                "the farmer MUST NOT be `a-bordo` of the tractor, and MUST be at the same field as the tractor (and the tool, when attaching). "
                "Enforce AT MOST ONE attached tool per tractor: `aggancia-attrezzo` requires `(not (attrezzato ?t))`, adds `(attrezzato ?t)` and the matching mounted predicate (`(ha-aratro ?t)` or `(ha-seminatore ?t)`), "
                "adds `(agganciato ?a ?t)`, and removes `(attrezzo-su-campo ?a ?f)`. "
                "`sgancia-attrezzo` requires `(attrezzato ?t)` and `(agganciato ?a ?t)`, restores `(attrezzo-su-campo ?a ?f)` at the tractor's field, and removes `(agganciato ?a ?t)`, `(attrezzato ?t)`, and the mounted predicate."
            )
            .add_rule(
                "CRITICAL FIELD WORK & SEQUENCE RULE: Enforce `arato` -> `seminato` -> `innaffiato`. "
                "Plowing (`arare-campo`, params `?f`, `?t`) requires `(trattore-su-campo ?t ?f)`, `(guidato ?t)`, `(ha-aratro ?t)`, and `(not (arato ?f))`, adding `(arato ?f)`. "
                "Sowing (`seminare-campo`, params `?f`, `?t`) requires `(trattore-su-campo ?t ?f)`, `(guidato ?t)`, `(ha-seminatore ?t)`, `(arato ?f)`, and `(not (seminato ?f))`, adding `(seminato ?f)`. "
                "Watering (`innaffiare-campo`, params `?f`, `?c`) requires `(contadino-su-campo ?c ?f)`, `(seminato ?f)`, and `(not (innaffiato ?f))`, adding `(innaffiato ?f)`."
            )
        )

        # 2. Regola opzionale/condizionale: compatibilità con il file di problema
        if current_domain_file_name == "farm_v1" :
            prompt_actions = prompt_actions.add_rule("CRITICAL COMPATIBILITY: Ensure action parameters and types strictly match the objects and initial state definitions from the Problem file snippet.")

        # 3. Specifiche di output, vincoli semantici strutturali e task finale 
        prompt_actions = ( prompt_actions
            .add_rule("CRITICAL VARIABLE MATCHING RULE: Every single variable name (e.g., ?c, ?t) used inside `preconditions` and `effects` MUST be strictly declared in the action's `params` list. Do NOT introduce new variables (like ?c2, ?f1, etc.) inside conditions if they are not defined in `params`.")
            .add_rule("""EXACT JSON STRUCTURE REQUIRED PER ACTION:
            {
                "name": "action-name",
                "params": [
                    {"variable": "?c", "type": "contadino"},
                    {"variable": "?t", "type": "trattore"}
                ],
                "preconditions": {
                    "conditions": ["(at ?c ?loc)", "(at ?t ?loc)"]
                },
                "effects": {
                    "add": ["(a-bordo ?c ?t)"],
                    "delete": ["(at ?c ?loc)"]
                },
                "desc": "Description of the action"
            }""")
            .set_task("Extract the necessary actions for the domain in JSON format. Ensure the JSON array is fully complete and closed with </actions>.")
        )

        prompt_actions.save_prompt(filename="custom_template/domain/custom_actions_prompt.md")
        custom_actions_prompt = load_custom_template(filepath="custom_template/domain/custom_actions_prompt.md")

        # Costruzione del prompt per la REVISIONE (FeedbackBuilder)
        prompt_revise = (
            PromptBuilder()
            .set_role("You are an expert PDDL Revision Agent. Your job is to fix failed PDDL component generations based on diagnostic feedback and validation errors.")
            .set_format("You MUST output the components wrapped in their exact XML tags using STRICT JSON arrays for ALL components.")
            .add_rule("CRITICAL FORMAT FOR <types>: Must be a VALID JSON ARRAY of objects (e.g., [{'name': '...', 'parent': '...'}]. NEVER write native PDDL text here. Do NOT include 'object' as a type).")
            .add_rule("CRITICAL FORMAT FOR <predicates>: Must be a VALID JSON ARRAY of objects with keys 'name', 'params' (containing a list of objects with 'variable' and 'type'), and 'desc'.")
            .add_rule("CRITICAL FORMAT FOR <actions>: Must be a VALID JSON ARRAY of action objects matching the expected schema (with 'name', 'params', 'preconditions', and 'effects'). NEVER write raw PDDL like '(:action ...)' inside <actions>.")
            .add_rule("CRITICAL VARIABLE MATCHING RULE: Every single variable name (like ?c, ?t, ?l, ?a, ?s) used inside preconditions and effects MUST be explicitly present in the action's 'params' list. NEVER use a variable in conditions/effects that is not declared in 'params'. If you need a variable, declare it in 'params' first.")
            .add_rule("""EXACT JSON STRUCTURE REQUIRED FOR ACTIONS IN <actions>:
            {
                "name": "action-name",
                "params": [
                    {"variable": "?c", "type": "contadino"},
                    {"variable": "?t", "type": "trattore"}
                ],
                "preconditions": {
                    "conditions": ["(predicate-name ?c ?t)"]
                },
                "effects": {
                    "add": ["(predicate-name ?c ?t)"],
                    "delete": ["(predicate-name ?c)"]
                },
                "desc": "Description"
            }""")
            .add_rule("CRITICAL PDDL RULE: Types and Predicates CANNOT share the same names. Every variable used in preconditions and effects MUST be declared in the action's parameters list.")
            .add_rule("Output ONLY the requested XML blocks containing valid JSON arrays. No conversational text, explanations, or markdown code blocks outside the XML tags.")
            .set_task("Revise the following PDDL component(s) based on the diagnostic feedback and errors provided below.\n{context}")
        )

        prompt_revise.save_prompt(filename="custom_template/domain/custom_revise_prompt.md")
        custom_revise_prompt = load_custom_template(filepath="custom_template/domain/custom_revise_prompt.md")

        return custom_prompt_prompt, custom_predicates_prompt, custom_actions_prompt, custom_revise_prompt
    #
    # 2. CASO ALTRI DOMINI (Blocksworld, Elevators, Gripper, ecc. -> Template di Default l2p)
    else:
        print(f"\n[INFO] Caricamento template di default di l2p per il dominio '{selected_folder}'...")
        
        default_types = load_default_template("domain", "prompt_types.md")
        default_predicates = load_default_template("domain", "prompt_predicates.md")
        default_actions = load_default_template("domain", "prompt_actions.md")
        default_revise = load_default_template("feedback", "prompt_revise.md")

        return default_types, default_predicates, default_actions, default_revise


def get_problem_prompts(selected_folder: str, current_problem_file_name: str):
    """
    In base alla cartella e al file selezionato, restituisce i 4 template necessari per generare problem.pddl:
    1. objects
    2. initial_states
    3. goal_states
    4. revise
    """
    default_objects = load_default_template("problem", "prompt_objects.md")
    default_initial_states = load_default_template("problem", "prompt_initial_states.md")
    default_goal_state = load_default_template("problem", "prompt_goal_states.md")
    default_revise = load_default_template("feedback", "prompt_revise.md")

    is_farm = (
        (selected_folder or "").lower() == "farm"
        or (current_problem_file_name or "").lower().startswith("farm")
    )

    if is_farm:
        print(f"\n[INFO] Caricamento prompt personalizzati per il problema '{selected_folder}'...")
        Path("custom_template/problem").mkdir(parents=True, exist_ok=True)

        symmetry_rule = (
            "\n\nCRITICAL SYMMETRIC ADJACENCY RULE: In PDDL, predicates like `(adiacente ?c1 ?c2)` are directional. "
            "Whenever the problem description states that two fields are adjacent or connected (e.g., 'campo1 e campo2 sono adiacenti'), "
            "you MUST ALWAYS generate BOTH directions in the initial state: `(adiacente campo1 campo2)` AND `(adiacente campo2 campo1)`."
        )

        tractor_state_rule = (
            "\n\nCRITICAL TRACTOR STATE PREDICATES RULE: Respect the domain's unary state predicates on tractors "
            "(such as `(guidato ?t)`, `(attrezzato ?t)`, and mounted-implement predicates like `(ha-aratro ?t)` / `(ha-seminatore ?t)`). "
            "In PDDL, predicates omitted from `:init` are false by default: ONLY include `(guidato ?t)` if a farmer starts aboard `?t`, "
            "and ONLY include `(attrezzato ?t)` (along with its matching mounted-implement predicate and `(agganciato ?a ?t)` instead of `(attrezzo-su-campo ?a ?f)`) "
            "if an implement starts attached to `?t` according to the problem description. Do NOT mark idle or unattached tractors as guided or equipped."
        )

        goal_rule = (
            "\n\nCRITICAL GOAL STRUCTURE RULE: Express ALL goal conditions as simple, flat, positive PDDL predicates whenever possible. "
            "Do NOT use `not` or nested logical expressions in the goal unless strictly unavoidable. "
            "For a detached tool on a field, always use `(attrezzo-su-campo <tool> <field>)`. "
            "Keep every goal item flat so it formats cleanly into valid PDDL without missing keys."
        )

        # Estendiamo i prompt di default aggiungendo la regola di simmetria
        custom_initial_states = default_initial_states + symmetry_rule + tractor_state_rule
        custom_goal_state = default_goal_state + goal_rule
        custom_revise = default_revise + symmetry_rule + tractor_state_rule

        Path("custom_template/problem/custom_problem_initial_states.md").write_text(
            custom_initial_states, encoding="utf-8"
        )
        Path("custom_template/problem/custom_problem_goal_states.md").write_text(
            custom_goal_state, encoding="utf-8"
        )
        Path("custom_template/problem/custom_problem_revise.md").write_text(
            custom_revise, encoding="utf-8"
        )

        return default_objects, custom_initial_states, custom_goal_state, custom_revise

    print(f"\n[INFO] Caricamento template di default di l2p per il problema '{selected_folder}'...")
    return default_objects, default_initial_states, default_goal_state, default_revise 
