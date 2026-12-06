# Dandelion — four specialist apps and shared Space

This is a runnable local prototype built using your GitHub Modelmaker repair, existing source material, and your SynthAi2 Chunk/ChunkStore retrieval code. It includes four separately trained tiny models, four independently opened apps, private notebooks, a recorded discovery cycle, a working research artifact builder, and PayPal checkout code.

## Open the apps

Run on a Linux computer with Python 3.11 or 3.12:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Then open:

| App | Local address |
|---|---|
| Human Design & Pattern Matching | http://127.0.0.1:7860/apps/human-design/ |
| Science & Research | http://127.0.0.1:7860/apps/science/ |
| Social Communication | http://127.0.0.1:7860/apps/social/ |
| Creation & Problem Solving | http://127.0.0.1:7860/apps/creation/ |
| Shared Space and Modelmaker | http://127.0.0.1:7860/admin/ |

These are four separate app routes, with independent chats, materials, models, notebooks, work actions, and products. They run on one local process. The same process coordinates Space and keeps the event ledger. They are not four separately hosted servers or Android APKs.

## What each app can do

**Human Design & Pattern Matching:** retrieves its own gate/center/source passages, records pattern observations, answers through its local experimental model, and preserves the source of each passage. It does not claim accurate chart calculations or validated understanding of people.

**Science & Research:** independently scans the Human Design source for conflicting duplicate mappings and generic generated entries. It also runs a reproducible two-group permutation test on real CSV observations, using chosen group/outcome columns. Findings are recorded with their limits; source consistency is not empirical validation of Human Design.

**Social Communication:** examines possible relationships between the other specialists' evidence, records shared terms and exchanges, and participates in the commercial experiment. The current relationship tool measures lexical overlap; it does not demonstrate deep social understanding. Economics remains exploratory. It does not send external messages to people.

**Creation & Problem Solving:** receives the other three specialists' contributions and builds a runnable Python search tool plus a discovery index. The ZIP contains actual source passages, notes, disagreements, and source evidence. Download it from the creator's Products tab; unzip and run `python search.py gate`. This is a narrow working research tool, not a general autonomous app builder.

Every app can add its own supported text/source files, retrieve its own knowledge, append observations, retrain its own tiny model, choose a bounded work action, create an experimental paid offer, and invite the four to work together. Retrieval uses your existing ChunkStore with real counted text features instead of its original dummy embeddings. No outside pretrained model is downloaded.

## Specialties and dimensional qualities

Specialties determine their material and practical work. Movement, Evolution, Being, and Design remain operating qualities that are selected independently within each app. The default explicitly leaves all qualities available; it does not assign a specialty to a dimension. Space is shared interaction, not a fifth model.

Existing storage keys retain the earlier names `Movement`, `Evolution`, `Being`, and `Design` for compatibility. Those directory names are legacy identifiers, not asserted specialty-to-dimension relationships. The UI and current provenance identify each specialty explicitly.

Each included model has **141,056 parameters**, trained for six epochs using a distinct source set. These are real experimental model weights, not four different prompts around one outside model. Their generative output remains limited and may be unusable. Role names and small-source training do not establish expertise. The app shows source-backed tool results even when the model produces no useful proposal. Additional domain material, evaluation, and training are still necessary for deep specialist competence.

## Discovery and learning

In shared Space, enter a real question and run a discovery cycle. The four consult their own materials, produce labeled experimental proposals, exchange results, and preserve disagreement. The scientist performs executable independent checks; the social specialist records tentative connections; the creator builds an artifact from all four contributions.

Each app has its own persistent notebook. New files are searchable immediately. Recorded experiences enter retrieval and subsequent retraining. Notes distinguish hypotheses, observations, interactions, and measured results. The ledger is append-only and event hashes are chained. The full export includes models, notebooks, artifacts, and recorded actions.

The included demonstration discovered conflicting gate-center entries and generated placeholder gate descriptions in the supplied source, and built a source-search tool from the findings. Those are actual source findings, not simulated sales or scientific discoveries.

## One-week experiment

Start/resume from the Four specialists tab. Each cycle performs a shared discovery round and lets each model choose a local work action. The seven-day wall-clock window begins on Start. The process must remain running. Pausing does not extend the window. Restarting resumes a running experiment from its saved state. A hosted service that sleeps cannot be claimed to run continuously.

**The experiment clock has not started in this delivered package.**

## Money

The four can choose actual model packages or source/research artifacts to offer and choose among $1, $3, $5, and $9 trial prices. The candidates, scores, prices, and results are logged. This is an unvalidated bounded experiment, not demonstrated market reasoning or a guarantee of sales. Creating offers does not mean anyone has paid. No spending tools are exposed.

PayPal checkout creates server-priced orders, checks completed captures against product identity/currency/price, and unlocks the actual download only after verification. Sandbox payments are separate from live sales. Configure these privately on the server:

- `PAYPAL_CLIENT_ID` and `PAYPAL_CLIENT_SECRET`: credentials from your PayPal business app. Keep the secret out of chat and source code.
- `PAYPAL_MODE`: `sandbox` for tests or `live` for actual payments.
- `PUBLIC_BASE_URL`: this running app's public HTTPS URL.
- `ADMIN_USER` and `ADMIN_PASSWORD`: protect the owner apps for public hosting.
- `HOST`: default `127.0.0.1`; use `0.0.0.0` only for public hosting with owner authentication.
- `PORT`: default `7860`.
- `DANDELION_DATA`: persistent data folder, default `data` alongside this app.

PayPal dashboard: https://developer.paypal.com/dashboard/applications

**No live PayPal account is connected, no public checkout is deployed, and no real payment has been recorded.** PayPal totals are gross before fees/refunds. Refunds, disputes, tax, and webhook reconciliation are not implemented; consult PayPal for those records. A persistent public host and private credentials remain necessary to sell online.

## Existing system integration limits

Conway Automaton was cloned and inspected. Its default spawning uses paid Conway cloud machines; this local app does not run its full runtime or claim cloud replication is wired. The complete Synthia mesh, Linux app mounting, all Klein tool modes, and the broader autonomous builder are not yet connected. Source files used for training are not misrepresented as executable connected tools. The verified parts here are the local four-app experiment, source retrieval/checks, CSV testing, research artifact creation, event history, and mocked PayPal payment delivery.

## Source receipts

- Modelmaker implementation: `justappgrabbin/Stellarproximology-lab`, commit `b279ff0169f186a2bed729e390f2a518f38481d0`, `Modelmaker-repair/app.py`. Its existing trainer remains embedded in the Modelmaker tab. The next-token training target was corrected to avoid shifting twice.
- Domain/source material and ChunkStore: `justappgrabbin/Synthai2`, commit `cfbe3ee3018c41fc8abe6e1734eee5b630595a3f`.
- Inspected Automaton: `Conway-Research/automaton`, commit `d8f816881fd24b6f5e3d616e59edec387a447667`.

Only wired runtime files, actual training/retrieval material, trained models, recorded history, and actual generated research artifacts are packaged. Python dependencies install through requirements; the development environment is excluded.

## Verification

```bash
.venv/bin/python -m unittest -q test_payments test_research test_specialists
```

Ten checks passed: payment integrity/idempotency and locked delivery, append-only history, valid/invalid scientific data, separate specialist material/experience, cross-specialist evidence exchange, and execution of the generated search artifact. All four app routes and shared Space returned their actual UI successfully. Browser visual QA and a real PayPal sandbox purchase were not performed.
