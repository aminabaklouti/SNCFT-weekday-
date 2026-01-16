# GitHub Copilot / AI Agent Instructions — SNCFT Weekday Booster

Summary
- Small Flask mono-repo. The backend (Flask API) is the primary service; the frontend is a tiny static app.
- Design goal: keep business logic light in the backend, use events (RewardEvent) for granted rewards, and prefer clear, small changes.

Quick developer commands 🔧
- Create `.env` (see `backend/scripts/config.py` for env names).
- Initialize DB: `python backend/scripts/init_db.py` (calls `create_app()` + `db.create_all()`).
- Run dev server: `python backend/scripts/app.py` (app factory `create_app()`).
- Run tests: `pytest -q` from repository root (use `create_app()` and `app.test_client()` in tests).

Key patterns & architecture 🧭
- App factory: `backend/scripts/app.py` exports `create_app()`; use it in tests and scripts.
- Shared DB: import `db` from `backend/scripts/db.py` into models and resources.
- Models: `backend/models/` — UUID primary keys (String(36) using `str(uuid.uuid4())`), plural table names.
- Resources: `backend/resources/` — each resource registers a `Blueprint(..., url_prefix="/api/<resource>")`.

Auth & RBAC 🔐
- JWT via `flask-jwt-extended`; tokens include `additional_claims` (at least `email` and `role`) in `auth.login`.
- Protect endpoints with `@jwt_required()` and check role via `get_jwt()`:
  ```py
  claims = get_jwt()
  if claims.get('role') != 'admin':
      return jsonify({'msg':'Forbidden'}), 403
  ```

Endpoint & coding conventions ✅
- Validate inputs with `request.get_json(silent=True) or {}` and return 400 for missing/invalid fields.
- Persist pattern: construct model, `db.session.add(obj)`, `db.session.commit()`, return JSON + status code.
- Keep endpoints small and avoid adding cross-model relationships or heavy business logic in controllers.

Concrete examples (follow these file patterns) 🔍
- Auth: `backend/resources/auth.py` — `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`.
- Admin station create: `POST /api/stations` (admin-only, see RBAC snippet above).
- Weekday offers: `POST /api/weekday-offers` (admin-only), `GET /api/weekday-offers` (public list).
- User trips: `POST /api/user-trips` (auth required to declare a trip); `GET /api/user-trips/<id>/weekday-status` (auth required) must return `{is_weekday, train_trip_id, user_trip_id}` and must NOT create rewards.

Testing guidance 📋
- Use `create_app()` and `app.test_client()` for unit/integration tests.
- Create tokens in tests either via `auth.login` or `create_access_token(..., additional_claims=...)`.
- Add Insomnia example or `backend/test_insomnia.py` entries when adding endpoints.

Documentation & PR rules ✍️
- Small, focused PRs only. If adding endpoints: include tests, an Insomnia/curl example, and update `docs/conceptual_diagram.puml` if domain/API changes.
- Do NOT change DB schema/models without maintainer sign-off.

Discoverability / Maintainer questions ❗
- Confirm target Python version and CI runner (where tests should be executed).
- Provide `.env.example` and recommended Docker/Compose mappings if you want containerized development.

If any section is unclear or you want more examples (tests, Insomnia export, or a sample endpoint implementation), tell me which area to expand and I’ll add it. ✅

