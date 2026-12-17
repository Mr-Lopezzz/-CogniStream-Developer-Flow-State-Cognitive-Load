import { useEffect, useState } from "react";
import {
  Card,
  Metric,
  Text,
  Title,
  Badge,
  BarChart,
  DonutChart,
} from "@tremor/react";

const API_URL = "http://127.0.0.1:8000";

function App() {
  const [developers, setDevelopers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedDeveloper, setSelectedDeveloper] = useState("");

  // Fetch developer data from FastAPI
  useEffect(() => {
    async function fetchDevelopers() {
      try {
        const response = await fetch(`${API_URL}/api/developers`);

        if (!response.ok) {
          throw new Error("Unable to load developer data");
        }

        const data = await response.json();
        
        setDevelopers(data.developers);
        setSelectedDeveloper(data.developers[0]?.developer_id || "");
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }

    fetchDevelopers();
  }, []);

  // KPI calculations
  const totalEvents = developers.reduce(
    (sum, dev) => sum + dev.total_events,
    0
  );

  const totalCodingMinutes = developers.reduce(
    (sum, dev) => sum + dev.coding_minutes,
    0
  );

  const totalFlowBlocks = developers.reduce(
    (sum, dev) => sum + dev.potential_flow_blocks,
    0
  );

  const averageLoad = developers.length
    ? (
        developers.reduce(
          (sum, dev) => sum + dev.cognitive_load_indicator,
          0
        ) / developers.length
      ).toFixed(1)
    : 0;

  // Context switching chart data
  const contextData = developers.map((dev) => ({
    developer: dev.developer_id,
    "Context Switches": dev.context_switches,
  }));

  // Rank developers by coding minutes
  const rankedDevelopers = [...developers].sort(
    (a, b) => b.coding_minutes - a.coding_minutes
  );

  // Cognitive load chart data
    const loadData = developers.reduce((acc, dev) => {
    const existing = acc.find(
      (item) => item.category === dev.load_category
    );

    if (existing) {
      existing.count += 1;
    } else {
      acc.push({
        category: dev.load_category,
        count: 1,
      });
    }

    return acc;
  }, []);

  // Get the selected developer's data
  const selectedDeveloperData = developers.find(
    (dev) => dev.developer_id === selectedDeveloper
  );

  // Loading screen
  if (loading) {
    return (
      <main className="min-h-screen bg-[#090e1a] p-10 text-white">
        Loading CogniStream analytics...
      </main>
    );
  }

  // Error screen
  if (error) {
    return (
      <main className="min-h-screen bg-[#090e1a] p-10 text-white">
        <h1 className="text-xl font-bold">
          CogniStream API connection error
        </h1>

        <p className="mt-3 text-red-400">{error}</p>

        <p className="mt-2 text-slate-400">
          Check that your FastAPI server is running.
        </p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-[#090e1a] p-6 text-slate-100 md:p-10">

      {/* Header */}
      <header className="mb-10 flex flex-col justify-between gap-4 md:flex-row md:items-center">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.25em] text-blue-400">
            Developer Intelligence Platform
          </p>

          <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-white md:text-4xl">
            CogniStream
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Flow-State & Cognitive Load Analytics
          </p>
        </div>

        <Badge color="emerald" size="lg">
          API Connected · {developers.length} Developers
        </Badge>
      </header>

      {/* KPI Cards */}
      <section className="mb-8 grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Text>Total Activity Events</Text>
          <Metric className="text-white">{totalEvents}</Metric>
          <Text>Across all developers</Text>
        </Card>

        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Text>Total Coding Time</Text>
          <Metric className="text-white">
            {(totalCodingMinutes / 60).toFixed(1)} hrs
          </Metric>
          <Text>Recorded coding minutes</Text>
        </Card>

        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Text>Potential Flow Blocks</Text>
          <Metric className="text-white">{totalFlowBlocks}</Metric>
          <Text>At least 90 coding minutes</Text>
        </Card>

        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Text>Average Load Indicator</Text>
          <Metric className="text-white">{averageLoad}/100</Metric>
          <Text>Activity-based proxy</Text>
        </Card>

      </section>
      {/* Developer Selection */}
      <section className="mb-8">
        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Title>Developer Details</Title>
          <Text>Select a developer to view individual analytics</Text>

          <select
            value={selectedDeveloper}
            onChange={(event) =>
              setSelectedDeveloper(event.target.value)
            }
            className="mt-4 w-full max-w-sm rounded-lg border border-slate-700 bg-slate-800 px-4 py-3 text-white"
          >
            {developers.map((dev) => (
              <option
                key={dev.developer_id}
                value={dev.developer_id}
              >
                {dev.developer_id}
              </option>
            ))}
          </select>
        </Card>
      </section>

            {/* Selected Developer Analytics */}
      {selectedDeveloperData && (
        <section className="mb-8">
          <Title className="mb-4">
            Individual Performance: {selectedDeveloperData.developer_id}
          </Title>

          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

            <Card className="bg-slate-900 ring-1 ring-slate-800">
              <Text>Coding Minutes</Text>
              <Metric className="text-white">
                {selectedDeveloperData.coding_minutes}
              </Metric>
            </Card>

            <Card className="bg-slate-900 ring-1 ring-slate-800">
              <Text>Context Switches</Text>
              <Metric className="text-white">
                {selectedDeveloperData.context_switches}
              </Metric>
            </Card>

            <Card className="bg-slate-900 ring-1 ring-slate-800">
              <Text>Potential Flow Blocks</Text>
              <Metric className="text-white">
                {selectedDeveloperData.potential_flow_blocks}
              </Metric>
            </Card>

            <Card className="bg-slate-900 ring-1 ring-slate-800">
              <Text>Cognitive Load Indicator</Text>
              <Metric className="text-white">
                {selectedDeveloperData.cognitive_load_indicator.toFixed(2)}
              </Metric>
              <Text>{selectedDeveloperData.load_category} Load</Text>
            </Card>

          </div>
        </section>
      )}
      
      {/* Analytics Charts */}
      <section className="mb-8 grid grid-cols-1 gap-5 xl:grid-cols-2">

        {/* Context Switching Chart */}
        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Title>Context Switching by Developer</Title>
          <Text>Recorded activity transitions</Text>

          <BarChart
            className="mt-6 h-72"
            data={contextData}
            index="developer"
            categories={["Context Switches"]}
            colors={["blue"]}
            yAxisWidth={45}
            showLegend={false}
          />
        </Card>

        {/* Cognitive Load Distribution */}
        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Title>Cognitive Load Distribution</Title>
          <Text>Developers by indicator category</Text>

          <DonutChart
            className="mt-6 h-72"
            data={loadData}
            category="count"
            index="category"
            colors={["rose", "amber", "emerald"]}
            showLabel={false}
            showLegend={false}
          />

          {/* Custom Legend */}
          <div className="mt-4 flex flex-wrap justify-center gap-8">
            {loadData.map((item) => (
              <div
                key={item.category}
                className="flex items-center gap-2"
              >
                <span
                  className={`h-3 w-3 rounded-full ${
                    item.category === "High"
                      ? "bg-rose-500"
                      : item.category === "Moderate"
                      ? "bg-amber-500"
                      : "bg-emerald-500"
                  }`}
                />

                <span className="text-sm text-slate-300">
                  {item.category} ({item.count})
                </span>
              </div>
            ))}
          </div>
        </Card>

      </section>

      {/* Developer Performance Table */}
      <section className="mb-8">
        <Card className="bg-slate-900 ring-1 ring-slate-800">
          <Title>Developer Performance Overview</Title>
          <Text>Ranked by total recorded coding minutes</Text>

          <div className="mt-6 overflow-x-auto">
            <table className="w-full text-left text-sm">

              <thead className="border-b border-slate-700 text-slate-400">
                <tr>
                  <th className="p-3">Rank</th>
                  <th className="p-3">Developer</th>
                  <th className="p-3">Coding Minutes</th>
                  <th className="p-3">Context Switches</th>
                  <th className="p-3">Flow Blocks</th>
                  <th className="p-3">Load Indicator</th>
                  <th className="p-3">Category</th>
                </tr>
              </thead>

              <tbody>
                {rankedDevelopers.map((dev, index) => (
                  <tr
                    key={dev.developer_id}
                    className="border-b border-slate-800 hover:bg-slate-800/50"
                  >
                    <td className="p-3 font-bold text-blue-400">
                      #{index + 1}
                    </td>

                    <td className="p-3 font-semibold text-white">
                      {dev.developer_id}
                    </td>

                    <td className="p-3">
                      {dev.coding_minutes}
                    </td>

                    <td className="p-3">
                      {dev.context_switches}
                    </td>

                    <td className="p-3">
                      {dev.potential_flow_blocks}
                    </td>

                    {/* Load Indicator */}
                    <td className="p-3">
                      {dev.cognitive_load_indicator.toFixed(2)}
                    </td>

                    {/* Category */}
                    <td className="p-3">
                      <span
                        className={`rounded-md px-3 py-1 text-xs font-semibold ${
                          dev.load_category === "High"
                            ? "bg-rose-500/15 text-rose-400"
                            : dev.load_category === "Moderate"
                            ? "bg-amber-500/15 text-amber-400"
                            : "bg-emerald-500/15 text-emerald-400"
                        }`}
                      >
                        {dev.load_category}
                      </span>
                    </td>

                  </tr>
                ))}
              </tbody>

            </table>
          </div>
        </Card>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
        CogniStream · Developer Flow-State & Cognitive Load Analytics

        <br />

        Indicators are inferred from simulated activity data, not direct
        measurements of cognitive state.
      </footer>

    </main>
  );
}

export default App;
