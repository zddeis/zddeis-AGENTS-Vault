# Phone fallback rules

When work is blocked on a question for the user, use the phone fallback instead of waiting forever in chat. This applies systematically to the multiple-choice `question` tool popup shown above the composer while implementing a task.

- **Voice Q&A tools**: `tools["twilio-phone"].ask_phone({question})` calls the user, speaks the question (pt-PT) and listens via `<Gather input="speech dtmf">`; `tools["twilio-phone"].wait_for_answer({gather_id, timeout})` returns `{answered, speech, digits, confidence}`. Default destination is `default_to` in `~/.config/twilio-phone/credentials.json`.
- **Mandatory popup fallback**: EVERY time the `question` tool is used for a blocking/multiple-choice doubt during work, FIRST create the 30s `phone-fallback` automation below, THEN call `question` with the same `questionText`/`header`. Never call `question` without scheduling the fallback first (unless the user said not to call them).
- **Automation setup**: one-shot `automation` at `"in 30 seconds"`, name `phone-fallback`, expires `"in 10 minutes"`, timeout `"3 minutes"`, action `{type:"code", code, args:{questionText, header, options}}`. The code uses static tool references only (no `tools[var]` dynamic lookups); the T3 namespace is `tools["t3-code-6c31de8f6f57055e"]` on this environment (check `search` if the environment id changes).
- **Automation code template** (adapt `questionText`/`header`/`options` in `args`):

```js
const parse = (v) => {
  if (typeof v === "string") { try { return JSON.parse(v); } catch { return v; } }
  if (v && v.content && v.content[0] && v.content[0].text) { try { return JSON.parse(v.content[0].text); } catch { return v.content[0].text; } }
  return v;
};
const list = await tools["t3-code-6c31de8f6f57055e"].t3_pending_request({ action: "list" });
const ids = (list && list.requestIds) || [];
if (!ids.length) return { done: true, state: { skipped: "no pending requests" } };
let req = null;
for (const id of ids) {
  const r = await tools["t3-code-6c31de8f6f57055e"].t3_pending_request({ action: "read", requestId: id });
  const qs = (r && r.questions) || [];
  if (qs.some(q => q.question === input.args.questionText || q.header === input.args.header)) { req = r; break; }
}
if (!req) return { done: true, state: { skipped: "no matching question", ids } };
const q = req.questions.find(x => x.question === input.args.questionText) || req.questions[0];
const opts = q.options || [];
const optText = opts.map((o, i) => "Opção " + (i + 1) + ": " + o.label).join(". ");
const spoken = "Pergunta: " + q.question + ". " + optText + ". Diz o número ou o nome da opção depois do sinal, ou marca o número no teclado.";
const info = parse(await tools["twilio-phone"].ask_phone({ question: spoken }));
const ans = parse(await tools["twilio-phone"].wait_for_answer({ gather_id: info.gather_id, timeout: 60 }));
if (!ans || !ans.answered) return { done: true, state: { answered: false, requestId: req.requestId, gather_id: info.gather_id } };
const digits = String(ans.digits || "").trim();
const speech = String(ans.speech || "").trim();
const words = { um: 1, uma: 1, dois: 2, duas: 2, tres: 3, "três": 3, quatro: 4, cinco: 5, seis: 6, sete: 7, oito: 8, nove: 9 };
let chosen = null, why = "";
const tryIndex = (n) => { if (n >= 1 && n <= opts.length) { const o = opts[n - 1]; chosen = (o.value ?? o.label); return true; } return false; };
if (digits && tryIndex(Number(digits[0]))) why = "digits:" + digits;
if (chosen === null && speech) {
  const low = speech.toLowerCase();
  const m = low.match(/([1-9])/);
  if (m && tryIndex(Number(m[1]))) why = "speech-digit:" + speech;
  if (chosen === null) {
    const w = low.match(/\b(um|uma|dois|duas|tres|três|quatro|cinco|seis|sete|oito|nove)\b/);
    if (w && tryIndex(words[w[1]])) why = "speech-word:" + speech;
  }
  if (chosen === null) {
    const idx = opts.findIndex((o, i) => low.includes(String(o.label).toLowerCase()) || (o.value && low.includes(String(o.value).toLowerCase())) || low.includes("opção " + (i + 1)));
    if (idx >= 0) { const o = opts[idx]; chosen = (o.value ?? o.label); why = "speech-label:" + speech; }
    else if (q.allowCustomAnswer !== false) { chosen = speech; why = "custom-speech"; }
  }
}
if (chosen === null) return { done: true, state: { matched: false, speech, digits, requestId: req.requestId } };
const resp = await tools["t3-code-6c31de8f6f57055e"].t3_pending_request({ action: "respond", requestId: req.requestId, answers: { [q.id]: chosen } });
return { done: true, state: { matched: true, chosen, why, speech, digits, requestId: req.requestId, resp } };
```

- **Behaviour**: at 30s the automation lists pending T3 requests; if the user already answered the popup in chat there is no matching pending request and it does nothing (no call). Otherwise it calls the user, reads the question + numbered options, and maps keypad digits (first digit handles repeated digits like `333333` -> 3), spoken numbers/Portuguese number words, or option labels to the option (`value ?? label`; raw speech only when `allowCustomAnswer !== false`), then responds to the popup through `t3_pending_request respond` so the pending `question` tool returns that answer and the turn continues. If the call is not answered, leave the popup pending for chat.
- If the user answers the popup directly in chat before 30s, optionally delete the pending `phone-fallback` automation (`tools.automation.list` + `tools.automation.delete`); it also exits on its own because no matching pending request exists.
- **Direct call**: when the user asks for a call or says they are away, `ask_phone` + `wait_for_answer` can be used immediately without the 30s chat wait.
- **Don't call** if the user said not to call, or for trivial questions with no blocked work.
- Keep spoken questions short and clear; never read secrets over the phone. Trial calls include Twilio's trial disclaimer and only reach verified numbers in the sign-up country.
