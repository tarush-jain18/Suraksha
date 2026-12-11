# Changelog

## Unreleased

### Security
- **The dashboard no longer dispatches advisories on page load.** Previously every visit to the home page sent `POST /dispatch` (with `force=true`); in live mode each visitor would have emailed authorities. The unused `AutoDispatch` component that did the same was removed.
- `POST /api/cyclones/{id}/dispatch` requires `X-Admin-Key` = `SURAKSHA_ADMIN_KEY` (503 when unset). The Alerts page asks the operator for the key at send time and reports whether the dispatch was live or mock.
- Starting/stopping the monitor moved from `GET ?action=start|stop` to `POST /monitor/{start|stop}` with the admin key. `GET /monitor` (and `?action=status`) stays read-only. **Breaking** for anyone using the GET form to start/stop.

### Fixed
- Latitude/longitude query parameters are validated (422 for out-of-range values); `calculate_distance` rejects invalid or non-finite coordinates.
- Surge hazard is now gated by distance from the coast: zero beyond 100 km inland (was up to ~0.5 from wind alone). Coastline values are unchanged.
- Vulnerability scores are clamped to [0, 1] (negative inputs gave negative scores).
- The Earth Engine project is read from `EARTH_ENGINE_PROJECT` instead of a hard-coded project ID.
- Removed unused variables and imports flagged by ruff.

### Added
- 56 offline tests, ruff config, GitHub Actions (backend lint + tests, frontend type check), `.env.example`, `docs/MODEL.md`, `AUDIT_REPORT.md`, a "not an official forecast" notice.
