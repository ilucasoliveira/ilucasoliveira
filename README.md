<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/header-light.svg">
  <img width="100%" alt="Lucas de Oliveira Pimentel, Python back-end developer. BeyondPy, built solo: 561 lessons, 1,148 graded exercises, 4,000+ mutants the tests must reject, 16,000+ automated tests." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/header-dark.svg">
</picture>

I spent almost 5 years in data quality, where consistent data was the whole job. Now I build the systems that keep it consistent: FastAPI, PostgreSQL and Redis on the back end, React on the front. Below are my projects, each with how it's built and the decisions I'd defend in an interview.

<sub>Computer Science at UNA · [ilucasoliveira.dev](https://ilucasoliveira.dev) · [LinkedIn](https://www.linkedin.com/in/ilucasoliveira) · [Résumé (PDF)](https://ilucasoliveira.dev/cv-lucas-de-oliveira-en.pdf)</sub>

### What I work with

<picture>
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/stack-light.svg">
  <img width="100%" alt="Back end: Python in every project, FastAPI in 8 APIs, SQLAlchemy 2.0 with Alembic, Pydantic v2. Data: PostgreSQL, Redis, Supabase, Celery. Testing: pytest, Vitest, Playwright with axe-core. Front end: React, TypeScript, Vite, Tailwind CSS. Delivery: Docker, GitHub Actions, Render, Vercel. AI: Claude Code daily, with review, and the Claude API, which I teach in BeyondPy." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/stack-dark.svg">
</picture>

### Projects

<a href="https://beyondpy.com"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-beyondpy-light.svg"><img width="100%" alt="BeyondPy: learn Python by doing, then go beyond it. Built solo. Live. 90 modules, 1,148 exercises, 4,000+ mutants, 16,000 tests." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-beyondpy-dark.svg"></picture></a>

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/beyondpy-diagram-light.png"><img width="80%" alt="BeyondPy architecture: in the browser, the page and editor send code and tests to Web Workers running Pyodide and PGlite, which return a result per test. The page then POSTs only the result to FastAPI, which stores it in PostgreSQL." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/beyondpy-diagram-dark.png"></picture></p>

- **The server never runs student code.** Python and PostgreSQL run in the browser; the server only stores the result.
- **Exercises prove their own tests.** Every exercise ships with mutants, typical wrong answers that CI proves the tests reject.
- **Account isolation doesn't depend on memory.** A SQLAlchemy event adds the `user_id` filter to every query on the study tables.

[beyondpy.com](https://beyondpy.com) · [architecture](https://github.com/ilucasoliveira/beyondpy-showcase/blob/main/docs/architecture.md) · [engineering decisions](https://github.com/ilucasoliveira/beyondpy-showcase/blob/main/docs/engineering.md) <sub>(source private)</sub>

<a href="https://mysoundprint.vercel.app/demo"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-mysoundprint-light.svg"><img width="100%" alt="MySoundPrint: your Spotify listening history, turned into personal statistics. Live demo." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-mysoundprint-dark.svg"></picture></a>

<p align="center"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/mysoundprint-diagram-light.png"><img width="90%" alt="MySoundPrint architecture: an hourly GitHub Actions job (minute 7) POSTs collect-all to FastAPI on Render, and the React app on Vercel calls it with a JWT. FastAPI reads recently played tracks from the Spotify API (last 50 only), writes to PostgreSQL with ON CONFLICT DO NOTHING, and uses Redis for the per-user cache and the OAuth state, read with GETDEL." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/mysoundprint-diagram-dark.png"></picture></p>

- **History is caught while it exists.** Spotify only returns the last 50 plays, so a GitHub Actions job collects them hourly; `ON CONFLICT DO NOTHING` makes repeats harmless.
- **An OAuth `state` works once.** It lives in Redis and is consumed atomically with `GETDEL`.

[Live demo, no account needed](https://mysoundprint.vercel.app/demo) · [API](https://github.com/ilucasoliveira/mysoundprint-api) · [web](https://github.com/ilucasoliveira/mysoundprint-web) · [API docs](https://mysoundprint-api-yoco.onrender.com/docs)

<details>
<summary><b>The OAuth login, step by step</b></summary>
<br/>

Written by hand instead of with an OAuth library:

<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/oauth-diagram-light.png"><img width="100%" alt="OAuth sequence: Browser calls GET /auth/login; FastAPI stores oauth_state with a 5 minute TTL in Redis and redirects to Spotify with the state; the user approves and Spotify redirects to /auth/callback with code and state; FastAPI reads the state with GETDEL (missing means 400, a state works once), exchanges the code for tokens and redirects to the app with the session token in the URL fragment, which never reaches a server." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/oauth-diagram-dark.png"></picture>

</details>

<a href="https://github.com/ilucasoliveira/trace-verdict"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-traceverdict-light.svg"><img width="100%" alt="TraceVerdict: a regression harness for tool-using agents that judges the state left in the database. Open source. 40 scenarios, MCP and OpenTelemetry." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-traceverdict-dark.svg"></picture></a>

An agent is asked to move a meeting from 9:00 to 11:00. The calendar saves the move but the confirmation is lost, so a naive agent books it again. Both agents answer "Planning moved to 11:00"; only the database shows which one was right:

```diff
  id  owner  title     start  status
  2   Beto   Planning  15:00  active
- 1   Ana    Planning  09:00  active
+ 1   Ana    Planning  09:00  cancelled
+ 3   Ana    Planning  11:00  active
+ 4   Ana    Planning  11:00  active      <- duplicate
```

- **The verdict comes from the database, not the reply.** A verifier reads the calendar through a read-only connection, checks 5 invariants and shares no code with the agents.
- **A failure shrinks and travels.** `reduce` drops calls while the same invariants still break, and `package` zips a failed run that a reviewer can replay from a checkout.
- **No API key needed.** A local model through Ollama, an MCP server over stdio, OpenTelemetry spans, and PostgreSQL row locks for parallel batch workers.

[Repository](https://github.com/ilucasoliveira/trace-verdict) <sub>· Python, FastAPI, PostgreSQL, Docker, GitHub Actions</sub>

<a href="https://github.com/ilucasoliveira/lastro-api"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-lastro-light.svg"><img width="100%" alt="Lastro: answers about Brazilian financial regulation, from the official documents. In progress." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-lastro-dark.svg"></picture></a>

<picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/lastro-diagram-light.png"><img width="100%" alt="Lastro pipeline: Banco Central and CMN PDFs are extracted into text per page (built). Next, dashed: text is chunked with page numbers and embedded into PostgreSQL with pgvector; a question queries it, and the Claude API answers only from the retrieved chunks." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/lastro-diagram-dark.png"></picture>

<sub>Solid is built; dashed is next. RAG built step by step without a framework, so every stage can be tested on its own.</sub> · [Repository](https://github.com/ilucasoliveira/lastro-api)

#### Also built

<p>
<a href="https://my-own-bookshelf.vercel.app"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-my-own-bookshelf-light.svg"><img width="32%" alt="My Own BookShelf: full-stack digital library with a visitor mode the API enforces. Live." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-my-own-bookshelf-dark.svg"></picture></a>
<a href="https://github.com/ilucasoliveira/portfolio-tracker-api"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-portfolio-tracker-light.svg"><img width="32%" alt="Portfolio Tracker: positions and profit or loss from transaction history, with B3 quotes." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-portfolio-tracker-dark.svg"></picture></a>
<a href="https://github.com/ilucasoliveira/pokedex-api"><picture><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-pokedex-api-light.svg"><img width="32%" alt="Pokédex API: EBAC final project with JWT, Redis cache, 100+ tests and the Rota151 web app. Live." src="https://raw.githubusercontent.com/ilucasoliveira/ilucasoliveira/main/assets/project-pokedex-api-dark.svg"></picture></a>
</p>

<sub>BookShelf: [app](https://my-own-bookshelf.vercel.app) · [API](https://github.com/ilucasoliveira/personal-library-api) · [front end](https://github.com/ilucasoliveira/personal-library-frontend) · Pokédex: [live docs](https://pokedex-api-cb8d.onrender.com/docs) · [web app](https://rota151-9ykf.onrender.com) · Also: [Movies API](https://github.com/ilucasoliveira/movies-api) · [Daily Python Exercises](https://github.com/ilucasoliveira/daily-python-exercises). The APIs run on Render's free tier, so the first request after some idle time can take up to a minute.</sub>

### Before code

**Data Quality Assistant**, Neogrid (formerly Lett Digital) · remote · Oct 2021 – Jun 2026. About 1,000 SKUs a day across the Nestlé, Ambev and PepsiCo catalogs. When about 200 Nestlé SKUs were wrongly left unmonitored, I coordinated the client, Delivery and Customer Success until it was fixed the same day. That's where the habit in the table above comes from.

**Education:** B.Sc. in Computer Science, UNA (expected Dec 2027) · Full Stack Python, EBAC (May – Dec 2026, in progress)

