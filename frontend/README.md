# Suraksha — Dashboard (Next.js)

Frontend for Suraksha, the cyclone impact forecaster for Odisha. See the [main README](../README.md) for the full project.

```bash
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev        # http://localhost:3000
```

Pages live in `app/` (live-cyclones, impact-map, risk-analysis, alerts, gemini-advisory, historical-data, …); shared components in `app/components/`; API helpers in `app/lib/`.
