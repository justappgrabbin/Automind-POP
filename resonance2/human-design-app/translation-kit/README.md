# Human Design LLM — English translation kit

The Human Design LLM app (joyozhang333-lgtm/human-design-llm v0.7.1) runs inside AutoMind at
`/human-design-app/`. Its text is Chinese. This kit translates it to English without touching
any code.

- `catalog.json` — every Chinese passage the running app shows, in order (4,050), and where each appears.
- `translations/` — passages already translated (1,590), as `{"number": "English"}`.
- `for-chatgpt/part-01-of-10.txt` … `part-10-of-10.txt` — the 2,460 passages still to translate.
  Each line is `number<TAB>Chinese`.
- `returned/` — put ChatGPT's answers here, one file per part (`part-01.json`, …).
- `apply.py` — writes all English back into the app: `python3 apply.py ..   (run from inside translation-kit)`

## Instructions to paste to ChatGPT with each part

> Translate this Human Design app text from Chinese to English. Each line is `number<TAB>Chinese`.
> Reply with only a JSON object: `{"number": "English", ...}` — one entry for every line, same numbers.
>
> Rules:
> 1. Translate faithfully. Do not add, drop, soften or summarize anything.
> 2. Many lines are pieces of one sentence that the app joins with a value (a type, gate number,
>    center name…). Keep each piece's job: if the Chinese starts or ends mid-sentence, the English
>    must too. Keep a leading or trailing space where the English needs one to join the value.
> 3. 「 」 become “ ” in the same places, even when only one of them is in the line.
> 4. Use standard Human Design English: 生产者 Generator, 显示生产者 Manifesting Generator,
>    显示者 Manifestor, 投射者 Projector, 反映者 Reflector; 荐骨 Sacral, 情绪 Emotional / Solar Plexus,
>    脾 Splenic / Spleen, 意志力 Ego / Will, 头顶 Head, 阿姬娜 Ajna, 喉咙 Throat, G中心 G Center,
>    根部 Root; 人生角色 Profile, 权威 Authority, 策略 Strategy, 定义 Definition, 一分人 Single Definition,
>    二分人 Split Definition, 闸门 Gate, 通道 Channel, 爻/线 Line, 轮回交叉 Incarnation Cross,
>    人格面 Personality, 设计面 Design, 非自己 Not-Self, 签名 Signature.
>    “14 号闸门” = “Gate 14”.
> 5. If a line is a code pattern (it has things like `s*`, `(?:`, `.+?`), copy it back unchanged.
> 6. Markdown symbols (`#`, `##`, `-`, `**`) stay where they are.

Save each JSON reply as `returned/part-NN.json`, then run `apply.py`. Anything not yet
translated stays Chinese; nothing breaks.

## What was checked

With the 1,590 translations applied to a copy, the app's code compiles, all its data files load,
and it calculates a chart and generates its main reading and interpretation maps (half English,
half Chinese, as expected). The untouched original stays in `resonance2/sources/human-design-llm`.
