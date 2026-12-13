"""Ten questions, one at a time, to an OpenAI-compatible server with its default settings: saves each answer with its
time to first token, total time and tokens per second. usage: quiz.py URL OUT.json [MAX_TOKENS=8000]"""
import json, sys, time, urllib.request

url, out = sys.argv[1], sys.argv[2]
most = int(sys.argv[3]) if len(sys.argv) > 3 else 8000

QUESTIONS = [
    ("q01-conceptes", "Explica la diferència entre un procés i un fil d'execució, amb un exemple pràctic de quan triaries cadascun. Màxim 150 paraules."),
    ("q02-bug", "Aquesta funció Python té un error que fa que crides independents comparteixin dades. Explica l'error en una frase i dona la versió corregida.\n\n```python\ndef afegeix_alumne(nom, llista=[]):\n    llista.append(nom)\n    return llista\n```"),
    ("q03-sql", "Tinc dues taules: alumnes(id, nom, grup_id) i lliuraments(id, alumne_id, nota, data). Escriu una consulta SQL que torni, per a cada grup_id, la nota mitjana dels lliuraments i el nombre d'alumnes que han lliurat almenys una vegada, només per als grups amb mitjana superior a 6, ordenats de mitjana més alta a més baixa. Respon només amb la consulta i una línia d'explicació."),
    ("q04-raonament", "Un dipòsit s'omple amb l'aixeta A en 6 hores i amb l'aixeta B en 4 hores. Un desguàs el buida en 12 hores. Si obro A i B alhora amb el desguàs obert i el dipòsit buit, quantes hores triga a omplir-se? Mostra el càlcul breument i dona el resultat exacte."),
    ("q05-javascript", "Escriu en JavaScript una funció `debounce(fn, ms)` que retardi l'execució de `fn` fins que hagin passat `ms` mil·lisegons sense noves crides, conservant `this` i els arguments de l'última crida. Afegeix un exemple d'ús de dues línies."),
    ("q06-resum", "Resumeix en exactament tres punts, en català, aquest text:\n\nUn agent d'IA és un sistema que utilitza un model de llenguatge per decidir quines accions fer per assolir un objectiu. En lloc de respondre una sola vegada, l'agent treballa en un bucle: observa l'estat, tria una eina (per exemple llegir un fitxer, executar una ordre o cercar a la web), n'analitza el resultat i decideix el pas següent. Això li permet resoldre tasques llargues, però també introdueix riscos: pot repetir accions inútils, gastar molts tokens o executar ordres perilloses si no hi ha límits. Per això els agents solen tenir permisos restringits, un nombre màxim de passos i registres de tot el que fan."),
    ("q07-eina", "Dissenya la definició d'una eina (function calling, format OpenAI) anomenada `crea_tasca` per a un agent que gestiona tasques d'un projecte: títol obligatori, descripció opcional, prioritat entre baixa, mitjana i alta (per defecte mitjana) i data límit opcional en format ISO. Respon només amb el JSON de la definició."),
    ("q08-dni", "Escriu una funció Python `dni_valid(dni: str) -> bool` que comprovi un DNI espanyol: 8 dígits i una lletra, amb la lletra de control calculada amb el residu de dividir el número entre 23 sobre la cadena 'TRWAGMYFPDXBNJZSQVHLCKE'. Ha d'acceptar minúscules i espais al voltant. Respon amb un sol bloc de codi."),
    ("q09-complexitat", "Quina és la complexitat temporal i espacial d'aquest codi en funció de n = len(xs)? Justifica-ho en tres línies i proposa una versió O(n).\n\n```python\ndef te_duplicats(xs):\n    for i in range(len(xs)):\n        for j in range(i + 1, len(xs)):\n            if xs[i] == xs[j]:\n                return True\n    return False\n```"),
    ("q10-json", "Extreu les dades d'aquest text i respon NOMÉS amb un objecte JSON amb les claus nom, edat (enter), ciutat i llenguatges (llista ordenada alfabèticament, en minúscules), sense cap text addicional:\n\n«Em dic Marta Vila, tinc vint-i-set anys i visc a Girona. Programo sobretot en Python i Rust, i de tant en tant en Go.»"),
]

model = json.load(urllib.request.urlopen(url + "/v1/models", timeout=30))["data"][0]["id"]
rows = []
for qid, question in QUESTIONS:
    body = {"model": model, "messages": [{"role": "user", "content": question}], "max_tokens": most,
            "stream": True, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:  # TensorFold's /health reports live connections; vLLM's answers with an empty body
        busy = json.load(urllib.request.urlopen(url + "/health", timeout=10)).get("live", {}).get("connections")
    except ValueError:
        busy = None
    start = time.monotonic()
    first = first_answer = None
    content, reasoning, usage, finish = [], [], {}, None
    with urllib.request.urlopen(req, timeout=1800) as response:
        for raw in response:
            line = raw.decode().strip()
            if not line.startswith("data:") or line.endswith("[DONE]"):
                continue
            event = json.loads(line[5:])
            if event.get("usage"):
                usage = event["usage"]
            for choice in event.get("choices", []):
                delta = choice.get("delta", {})
                thought = delta.get("reasoning_content") or delta.get("reasoning") or ""
                text = delta.get("content") or ""
                if (thought or text) and first is None:
                    first = time.monotonic() - start
                if text and first_answer is None:
                    first_answer = time.monotonic() - start
                reasoning.append(thought)
                content.append(text)
                finish = choice.get("finish_reason") or finish
    total = time.monotonic() - start
    done = usage.get("completion_tokens", 0)
    thinking = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
    row = {"id": qid, "question": question, "content": "".join(content), "reasoning_chars": len("".join(reasoning)),
           "finish_reason": finish, "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": done,
           "reasoning_tokens": thinking, "ttft_s": first, "first_answer_s": first_answer, "total_s": total,
           "tok_s": done / (total - first) if first is not None and total > first else None,
           "other_connections_at_start": busy}
    rows.append(row)
    print(qid, "total", round(total, 1), "s, first answer text", None if first_answer is None else round(first_answer, 1),
          "s, tokens", done, "reasoning", thinking, "tok/s", None if row["tok_s"] is None else round(row["tok_s"], 1),
          "finish", finish, "busy", busy, flush=True)
json.dump({"url": url, "model": model, "max_tokens": most, "rows": rows}, open(out, "w"), ensure_ascii=False, indent=1)
