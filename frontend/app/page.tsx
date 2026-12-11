"use client";

import { useEffect, useState } from "react";
import Sidebar from "@/app/components/Sidebar";
import Topbar from "@/app/components/Topbar";
import CycloneHeader from "@/app/components/CycloneHeader";
import CurrentConditions from "@/app/components/CurrentConditions";
import RiskCard from "@/app/components/RiskCard";
import ForecastTimeline from "@/app/components/ForecastTimeline";
import ImpactOverview from "@/app/components/ImpactOverview";
import RiskDrivers from "@/app/components/RiskDrivers";
import RecentAlerts from "@/app/components/RecentAlerts";
import MapPanel from "@/app/components/MapPanel";
import type { DashboardData } from "@/app/lib/dashboard";

export default function Dashboard() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Advisories are dispatched by an operator from the Alerts page (with an
  // admin key). Opening the dashboard must never send anything to authorities.

  // ============================================================
  // LOAD DASHBOARD DATA
  // ============================================================
  useEffect(() => {
    let cancelled = false;

    async function loadDashboard() {
      try {
        const response = await fetch("/data/dashboard.json", {
          cache: "no-store",
        });

        if (!response.ok) {
          throw new Error(
            `Dashboard JSON returned ${response.status}`
          );
        }

        const json = (await response.json()) as DashboardData;

        if (!cancelled) {
          setData(json);
        }
      } catch (err) {
        if (!cancelled) {
          setError(
            err instanceof Error
              ? err.message
              : "Unable to load dashboard data."
          );
        }
      }
    }

    loadDashboard();

    return () => {
      cancelled = true;
    };
  }, []);

  // ============================================================
  // ERROR SCREEN
  // ============================================================
  if (error) {
    return (
      <main className="app">
        <Sidebar />

        <div className="main">
          <Topbar />

          <div className="content">
            <section
              className="card"
              style={{ padding: 32 }}
            >
              <h2>Dashboard data could not be loaded</h2>

              <p>{error}</p>

              <p>
                Confirm that{" "}
                <code>public/data/dashboard.json</code>{" "}
                exists and that{" "}
                <code>/data/dashboard.json</code>{" "}
                opens in the browser.
              </p>
            </section>
          </div>
        </div>
      </main>
    );
  }

  // ============================================================
  // LOADING SCREEN
  // ============================================================
  if (!data) {
    return (
      <main className="app">
        <Sidebar />

        <div className="main">
          <Topbar />

          <div className="content">
            <section
              className="card"
              style={{ padding: 32 }}
            >
              <h2>Loading cyclone dashboard…</h2>

              <p>
                Reading the latest processed dashboard
                data.
              </p>
            </section>
          </div>
        </div>
      </main>
    );
  }

  // ============================================================
  // FORECAST DATA
  // ============================================================
  const forecastPoints = [
    ...(data.forecast?.observed ?? []),
    ...(data.forecast?.projected ?? []),
  ];

  // Prevent unused variable warning if forecastPoints
  // is not currently needed by another component.
  void forecastPoints;

  // ============================================================
  // MAIN DASHBOARD
  // ============================================================
  return (
    <main className="app">

      {/* ======================================================
          SIDEBAR
          ====================================================== */}
      <Sidebar />

      {/* ======================================================
          MAIN CONTENT
          ====================================================== */}
      <div className="main">

        <Topbar />

        <div className="content">

          {/* Cyclone Header */}
          <CycloneHeader data={data} />

          {/* ==================================================
              MAP + CURRENT CONDITIONS + RISK
              ================================================== */}
          <div className="main-grid">

            <div className="left-column">
              <MapPanel data={data} />
            </div>

            <div className="right-column">
              <CurrentConditions data={data} />
              <RiskCard data={data} />
            </div>

          </div>

          {/* ==================================================
              FORECAST
              ================================================== */}
          <ForecastTimeline data={data} />

          {/* ==================================================
              IMPACT + RISK + ALERTS
              ================================================== */}
          <div className="bottom-grid">

            <ImpactOverview data={data} />

            <RiskDrivers data={data} />

            <RecentAlerts data={data} />

          </div>

        </div>
      </div>
    </main>
  );
}